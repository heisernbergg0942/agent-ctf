#!/usr/bin/env python3
"""Dark Port (GovWare2026 REV) — protocol client + probe suite.

Re-creates the fully reversed protocol (see writeup.md) and runs the decisive
experiments that were still missing when the session ended:

  1. handshake        : 0x01 -> type 0x02, 4-byte session nonce
  2. oracle           : 0x07 -> per-position byte substitution
  3. avalanche test   : flip 1 input byte, count changed output bytes
                        (positional-independent vs. chained cipher)
  4. nonce harvest    : same-connection + cross-connection (PRNG analysis)
  5. checksum pairs   : leaked (frame -> expected ck) data + before/after-0x01
                        comparison to test whether the checksum is session-keyed
  6. auth probe       : 0x03 with a candidate list; prints anything that is not
                        the usual error-06 denial (that would be the flag path)
  7. --recover-tables : re-recover the 8 per-position S-boxes to Ttables.json

Protocol:
  frame = b"DK" | ver 0x01 | type | len(2, big-endian) | payload | cksum(2)
  A wrong checksum gets error frame type 0x06 with payload [0x03, ck_hi, ck_lo]
  -- the server leaks the correct checksum; resend with it.

Usage:
  python3 solve.py [host] [port] [--recover-tables]
"""

import json
import random
import sys

from pwn import remote, context

context.log_level = "error"

HOST = sys.argv[1] if len(sys.argv) > 1 else "ec2-16-146-117-69.us-west-2.compute.amazonaws.com"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9001

MAGIC = b"DK"
VER = 0x01
TFILE = "Ttables.json"


# ---------------------------------------------------------------- protocol

def frame(ty: int, payload: bytes = b"", ck: bytes = b"\x00\x00", ver: int = VER) -> bytes:
    return MAGIC + bytes([ver, ty]) + len(payload).to_bytes(2, "big") + payload + ck


def readframe(p, timeout: int = 8):
    hdr = p.recvn(6, timeout=timeout)
    if len(hdr) < 6:
        return None
    ln = int.from_bytes(hdr[4:6], "big")
    if ln > 0x2000:                      # absurd length: server sent an error frame
        return hdr
    rest = p.recvn(ln + 2, timeout=timeout)
    return hdr + rest if len(rest) == ln + 2 else None


def query(p, ty: int, payload: bytes, ver: int = VER):
    """Send a frame; on the checksum error the server leaks the correct
    checksum ([0x03, ck_hi, ck_lo] payload) -- resend with it."""
    for _ in range(2):
        p.send(frame(ty, payload, ver=ver))
        r = readframe(p)
        if r is None:
            return None
        if r[3] == 0x06 and r[5] == 3 and len(r) >= 9:   # bad checksum + leak
            p.send(frame(ty, payload, ck=r[7:9], ver=ver))
            r = readframe(p)
            if r is None:
                return None
        return r
    return None


def info(r):
    if r is None:
        return None
    ln = int.from_bytes(r[4:6], "big")
    return r[3], r[6:6 + ln], r[-2:]


def denied(r) -> bool:
    """The usual 0x03 reply: error frame (type 6), code 6 'forbidden'."""
    return r is not None and r[3] == 0x06 and len(r) > 6 and r[6] == 6


# ---------------------------------------------------------------- probes

def handshake(p):
    t, pl, ck = info(query(p, 0x01, b"AAAA"))
    print(f"[+] 0x01 -> type {t:#04x} nonce {pl.hex()} ck {ck.hex()}")
    return pl


def oracle(p, x: bytes):
    t, pl, ck = info(query(p, 0x07, x))
    return pl


def avalanche(p, rounds: int = 8):
    """Flip one input byte; positional-independent cipher => exactly one output
    byte changes. Chained cipher => this-position-and-later change."""
    print("[*] avalanche test (0x07):")
    random.seed(0xDA2C)
    for _ in range(rounds):
        base = bytes(random.randrange(256) for _ in range(8))
        rb = oracle(p, base)
        if rb is None:
            print("    ! no reply")
            return
        changed = {}
        for pos in range(8):
            x = bytearray(base)
            x[pos] ^= 0x01
            rx = oracle(p, bytes(x))
            if rx is None:
                continue
            diff = tuple(i for i in range(8) if rx[i] != rb[i])
            changed[pos] = diff
        one_byte = all(len(d) == 1 and d[0] == k for k, d in changed.items())
        print(f"    base {base.hex()} -> {rb.hex()}")
        for pos, diff in changed.items():
            print(f"      flip in[{pos}]: outdiff {diff}")
        print(f"    => {'POSITIONAL-INDEPENDENT' if one_byte else 'CHAINED / MIXING cipher'}")


def harvest_nonces(same: int = 12, conns: int = 4):
    print(f"[*] nonce harvest ({same} same-conn, {conns}x2 cross-conn):")
    p = connect()
    same_n = [handshake(p) for _ in range(same)]
    p.close()
    print("    same-conn :", " ".join(n.hex() for n in same_n))
    cross = []
    for _ in range(conns):
        try:
            p = connect()
            ns = [handshake(p) for _ in range(2)]
            p.close()
            cross.append([n.hex() for n in ns])
        except Exception as e:  # noqa: BLE001
            cross.append(["ERR", str(e)])
    print("    cross-conn:", cross)
    print("    (feed these into an LCG/xorshift/time-seed fitter; if predictable,")
    print("     try 0x03 with the *predicted next nonce*)")


def checksum_pairs():
    print("[*] checksum leak pairs (for reversing the checksum fn):")
    p = connect()
    tests = [
        (0x07, b"AAAA"), (0x07, b"AAAB"), (0x07, b"BAAA"), (0x07, b"AABA"),
        (0x07, b""), (0x07, b"\x00"), (0x07, b"\x00\x00"), (0x07, b"\x01"),
        (0x07, b"ABCDEFGH"), (0x07, b"AAAABBBB"), (0x07, b"\xff" * 4),
        (0x01, b""), (0x01, b"A"), (0x03, b"AAAA"), (0x05, b"AAAA"),
        (0x02, b""), (0x04, b""),
    ]
    pairs = []
    for ty, pl in tests:
        p.send(frame(ty, pl))
        r = readframe(p)
        if r is None:
            continue
        if r[3] == 0x06 and r[5] == 3 and len(r) >= 9:
            pairs.append((frame(ty, pl).hex(), r[7:9].hex()))
    # session-keyed? same frame before vs. after arming 0x01
    p.send(frame(0x07, b"AAAA"))
    r = readframe(p)
    ck_before = r[7:9].hex() if r and len(r) >= 9 else "?"
    query(p, 0x01, b"AAAA")
    p.send(frame(0x07, b"AAAA"))
    r = readframe(p)
    ck_after = r[7:9].hex() if r and len(r) >= 9 else "?"
    p.close()
    for f, ck in pairs:
        print(f"    {f} -> {ck}")
    print(f"    ck(0x07,'AAAA') before 0x01: {ck_before}  after: {ck_after}"
          f"  {'SESSION-KEYED!' if ck_before != ck_after else 'session-independent'}")
    print("    (try CRC-16 variants: poly/init/reflect over header+payload)")


def auth_probe(candidates):
    print(f"[*] 0x03 auth probe ({len(candidates)} candidates):")
    p = connect()
    handshake(p)
    hits = 0
    for c in candidates:
        r = query(p, 0x03, c)
        if r is None:
            p.close()
            p = connect()
            handshake(p)
            r = query(p, 0x03, c)
        if not denied(r):
            t, pl, ck = info(r)
            print(f"    [!] HIT {c!r} -> type {t:#04x} payload {pl.hex()}")
            if b"flag{" in pl or b"flag" in pl.lower():
                print(f"[+] FLAG-CANDIDATE: {pl!r}")
            hits += 1
    p.close()
    print(f"    {hits} non-denial replies" if hits else "    all denied (06) -- as before")


def recover_tables(positions: int = 8):
    """Recover the per-position S-boxes with fixed filler (as originally done).
    NOTE: valid for the filler context only if the cipher chains positions."""
    tables = []
    for pos in range(positions):
        box = [0] * 256
        for v in range(256):
            payload = bytearray(b"\x00" * positions)
            payload[pos] = v
            out = oracle(connect.current, bytes(payload))
            if out is None or len(out) != positions:
                print(f"    ! table recovery failed at pos {pos} val {v}")
                return None
            box[v] = out[pos]
        if len(set(box)) != 256:
            print(f"    ! pos {pos} not bijective (chained cipher?)")
        tables.append(box)
        print(f"    pos {pos} recovered ({'bijective' if len(set(box)) == 256 else 'NOT bijective'})")
    with open(TFILE, "w") as f:
        json.dump(tables, f)
    print(f"[+] tables written to {TFILE}")
    return tables


def connect():
    p = remote(HOST, PORT, timeout=10)
    connect.current = p
    return p


connect.current = None


# ---------------------------------------------------------------- main

def main():
    print(f"[*] Dark Port client -> {HOST}:{PORT}")
    try:
        p = connect()
    except Exception as e:  # noqa: BLE001
        print(f"[-] connect failed: {e}")
        print("    (the AWS box is ephemeral -- redeploy and pass host/port)")
        return

    nonce = handshake(p)

    x = bytes(random.randrange(256) for _ in range(8))
    out = oracle(p, x)
    print(f"[+] 0x07 oracle: {x.hex()} -> {out.hex()}")

    r = query(p, 0x03, b"AAAA")
    t, pl, ck = info(r)
    print(f"[+] 0x03 sanity: type {t:#04x} payload {pl.hex()} (06 = forbidden, as always)")
    p.close()

    try:
        avalanche()
    except Exception as e:  # noqa: BLE001
        print(f"[-] avalanche failed: {e}")

    try:
        harvest_nonces(same=8, conns=3)
    except Exception as e:  # noqa: BLE001
        print(f"[-] nonce harvest failed: {e}")

    try:
        checksum_pairs()
    except Exception as e:  # noqa: BLE001
        print(f"[-] checksum pairs failed: {e}")

    cands = [
        b"", b"AAAA", nonce, nonce.hex().encode(), str(int.from_bytes(nonce, "big")).encode(),
        b"operator", b"admin", b"warden", b"darkport", b"d4rk_p0rt", b"flag",
    ]
    try:
        auth_probe(cands)
    except Exception as e:  # noqa: BLE001
        print(f"[-] auth probe failed: {e}")

    if "--recover-tables" in sys.argv:
        try:
            p = connect()
            recover_tables()
            p.close()
        except Exception as e:  # noqa: BLE001
            print(f"[-] table recovery failed: {e}")

    print("[*] done -- see writeup.md for the full findings and next-step list")


if __name__ == "__main__":
    main()
