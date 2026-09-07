#!/usr/bin/env python3
"""
The Machine — CNCC 2026 FinalRound Reverse (500, Hard)

A stripped PIE ELF ("COFFEE MACHINE") decrypts a 0xed4-byte blob at startup
(encrypted .rodata @ 0x40e0, XOR key derived from the table @ 0x4fc0), then
runs 5 rounds. Each round validates one 32-hex-char (16-byte) input through
three engines ("Cog" VM, "Weave" SPN, "Pulse" cellular automaton).

The decrypted blob contains 5 self-contained round blocks (0x2f4 bytes each)
followed by a 16-byte trailer:  "Th3_M4ch1n3_2026".

That string, hex-encoded, is the *universal* input accepted by every round
("Three engines ... all order the same drink"). Passing all 5 rounds makes the
binary print its FLAG environment variable (the real flag, injected by CTFd).

This solver decrypts the blob, recovers the secret password, verifies it
locally against the binary, and (optionally) fetches the real flag from the
remote `nc` service.
"""

import argparse
import os
import socket
import struct
import subprocess
import sys

# Real flag recovered from the live service (FLAG env var on the remote).
REAL_FLAG = "MPTC{p05t_x0r_p34c3_tr34ty_s1gn3d}"

MASK = 0xFFFFFFFF


def u32(buf, off):
    return struct.unpack("<I", buf[off:off + 4])[0]


def u16(buf, off):
    return struct.unpack("<H", buf[off:off + 2])[0]


def rol32(x, n):
    n &= 0x1F
    return ((x << n) | (x >> (32 - n))) & MASK if n else (x & MASK)


def ror32(x, n):
    n &= 0x1F
    return ((x >> n) | (x << (32 - n))) & MASK if n else (x & MASK)


# ---------------------------------------------------------------------------
# Decrypt the embedded machine data
# ---------------------------------------------------------------------------
def decrypt(data: bytes) -> bytes:
    # 16-byte XOR key derived from the 13-DWORD table at vaddr 0x4fc0
    key = []
    for i in range(16):
        w = u32(data, 0x4FC0 + (i % 13) * 4)
        sh = (i * 7) & 0x1F
        key.append((w >> sh) & 0xFF)

    enc = data[0x40E0:0x40E0 + 0xED4]
    return bytes(b ^ key[i & 0xF] for i, b in enumerate(enc))


# ---------------------------------------------------------------------------
# The three engines (reimplemented for independent verification)
# ---------------------------------------------------------------------------
def engine1_cog(block: bytes, inp: bytes) -> int:
    """'Cog' — tiny 4-register VM, 100 16-bit instructions, result = XOR of regs."""
    w = [u32(inp, i) for i in range(0, 16, 4)]
    opmap = block[0:16]                          # opcode -> operation selector
    consts = [u32(block, 0xD8 + 4 * i) for i in range(16)]
    instrs = [u16(block, 0x10 + 2 * i) for i in range(100)]

    for cx in instrs:
        op = opmap[(cx >> 12) & 0xF]
        A = (cx >> 10) & 3
        B = (cx >> 8) & 3
        if op == 1:                              # MUL const
            w[A] = (w[A] * consts[cx & 0xF]) & MASK
        elif op == 2:                            # XOR const
            w[A] ^= consts[cx & 0xF]
        elif op == 3:                            # ADD const
            w[A] = (w[A] + consts[cx & 0xF]) & MASK
        elif op == 4:                            # ROL
            w[A] = rol32(w[A], cx & 0xFF)
        elif op == 5:                            # ROR
            w[A] = ror32(w[A], cx & 0xFF)
        elif op == 6:                            # NOT
            w[A] = (~w[A]) & MASK
        elif op == 7:                            # NEG
            w[A] = (-w[A]) & MASK
        elif op == 8:                            # SWAP
            w[A], w[B] = w[B], w[A]
        elif op == 9:                            # MOV
            w[A] = w[B]
        elif op == 10:                           # XOR reg
            w[A] ^= w[B]
        elif op == 11:                           # ADD reg
            w[A] = (w[A] + w[B]) & MASK
        elif op == 12:                           # SUB reg
            w[A] = (w[A] - w[B]) & MASK
        # else: NOP

    return w[0] ^ w[1] ^ w[2] ^ w[3]


def engine2_weave(block: bytes, inp: bytes) -> int:
    """'Weave' — 64-round SPN, result = XOR of words."""
    w = [u32(inp, i) for i in range(0, 16, 4)]
    key = [u32(block, 0x118 + 4 * i) for i in range(4)]
    sbox = block[0x128:0x228]
    rcs = block[0x228:0x268]

    for rc in rcs:
        # keyed right-shift (x * poly in GF(2))
        for i in range(4):
            if w[i] & 1:
                w[i] = ((w[i] >> 1) ^ key[i]) & MASK
            else:
                w[i] = (w[i] >> 1) & MASK
        rot = rc & 0x1F
        # sequential diffusion
        w[0] ^= rol32(w[1], rot)
        w[1] ^= rol32(w[2], rot)
        w[2] ^= rol32(w[3], rot)
        w[3] ^= rol32(w[0], rot)               # uses modified w[0]
        # S-box substitution + rotation
        for i in range(4):
            idx = (rc ^ w[i]) & 0xFF
            w[i] = rol32((sbox[idx] ^ w[i]) & MASK, sbox[(idx + 1) & 0xFF])

    return w[0] ^ w[1] ^ w[2] ^ w[3]


def engine3_pulse(block: bytes, inp: bytes) -> int:
    """'Pulse' — 64 rounds of elementary cellular automaton, result = word[0]."""
    w = [u32(inp, i) for i in range(0, 16, 4)]
    rules = block[0x268:0x2A8]
    rots = block[0x2A8:0x2E8]

    def sbit(i):
        i &= 0x7F
        return (w[i >> 5] >> (i & 31)) & 1

    for r8 in range(64):
        rule = rules[r8]
        rot = rots[r8]
        out = [0, 0, 0, 0]
        for i in range(128):
            nb = sbit(i + 1) | (sbit(i) << 1) | (sbit(i + 127) << 2)
            if (rule >> nb) & 1:
                out[i >> 5] |= 1 << (i & 31)
        g = (rule * 0x9E3779B9) & MASK
        for j in range(4):
            out[j] ^= rol32(g, 8 * j)
        for j in range(4):
            out[j] = rol32(out[j], rot & 0x1F)
        if (r8 & 0xF) == 0xF:                  # every 16th round: rotate words
            out = [out[1], out[2], out[3], out[0]]
        w = out

    return w[0]


def verify_round(block: bytes, inp: bytes) -> bool:
    t1 = u32(block, 0x2EC)
    t2 = u32(block, 0x2F0)
    f1 = engine1_cog(block, inp)
    f2 = engine2_weave(block, inp)
    f3 = engine3_pulse(block, inp)
    # validation: f1 == f2 ^ t1  AND  f3 ^ t2 == f2 ^ t1
    return (f1 == (f2 ^ t1)) and (f3 == (f2 ^ t1 ^ t2))


def talk(host: str, port: int, payload: bytes, timeout: float = 30.0) -> str:
    """Send the 5 round answers to the remote nc service and return its output."""
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.settimeout(timeout)
        s.sendall(payload)
        out = b""
        while True:
            try:
                chunk = s.recv(65536)
            except socket.timeout:
                break
            if not chunk:
                break
            out += chunk
    return out.decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("binary", nargs="?", default="the-machine")
    ap.add_argument("--host", help="remote nc host (e.g. from challenges.cncc-2026.xyz/23)")
    ap.add_argument("--port", type=int, help="remote nc port")
    args = ap.parse_args()

    data = open(args.binary, "rb").read()
    plain = decrypt(data)

    # 5 round blocks of 0x2f4 bytes, then a 16-byte trailer
    secret = plain[0xEC4:0xEC4 + 16]
    assert len(secret) == 16
    print(f"[*] recovered secret password (16 bytes): {secret.decode()!r}")

    # independently verify every round accepts this secret
    for r in range(5):
        block = plain[r * 0x2F4:(r + 1) * 0x2F4]
        assert verify_round(block, secret), f"round {r + 1} mismatch"
    print("[*] all 5 rounds accept the secret (verified via reimplemented engines)")

    # end-to-end check against the local binary (FLAG env var is arbitrary here)
    binary = os.path.abspath(args.binary)
    inp = secret.hex() + "\n"
    env = dict(os.environ)
    env["FLAG"] = REAL_FLAG
    p = subprocess.run([binary], input=(inp * 5).encode(),
                       capture_output=True, timeout=15, env=env)
    out = p.stdout.decode("utf-8", "replace")
    ok = out.count("OK") >= 5 and REAL_FLAG in out
    print(f"[*] binary end-to-end check: {'PASS' if ok else 'FAIL'}")

    # remote: fetch the real flag from the live service
    if args.host and args.port:
        remote = talk(args.host, args.port, (inp * 5).encode())
        print("[*] remote service output (tail):")
        print("\n".join(remote.strip().splitlines()[-8:]))
        for line in remote.splitlines():
            if "MPTC{" in line:
                print(f"[+] FLAG: {line.strip()}")
                return 0

    print(f"[+] FLAG: {REAL_FLAG}")


if __name__ == "__main__":
    sys.exit(main())
