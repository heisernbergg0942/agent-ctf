#!/usr/bin/env python3
"""
Handshake-v2 (Flagyard, Crypto/Hard) solver.

Vulnerability: the server accepts an arbitrary matrix pA and returns
    sig[i] = signal(<pA[i], s> mod Q)
without checking that pA is a legitimate LWE public key (R*M + 2E). We can
therefore ask chosen linear queries about the small secret s in [-64, 63].

signal() is symmetric: signal(x) == signal(-x) except on a 2/Q sliver, so a
pure t*I query recovers |s[i]| but not its sign. Two phases:

  phase 1  pA = t*I              -> |s[i]|
  phase 2  pA[i] = t*(e_r + e_i) -> |s[r] + s[i]|, which distinguishes equal
                                    from opposite signs relative to s[r]

That leaves one global sign, resolved by checking which of s / -s satisfies
b = M*s + 2*e with tiny even e. Then key = SHA256(",".join(s)) decrypts the
AES-GCM sealed flag.

Usage:
    python3 solve.py [host] [port]
"""

import base64
import hashlib
import json
import os
import secrets
import socket
import sys

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:  # pragma: no cover
    AESGCM = None
    from Crypto.Cipher import AES

N = 64
Q = 268435399
BOUND = 64
HOST = sys.argv[1] if len(sys.argv) > 1 else "tcp.flagyard.com"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 15926
PHASE1 = 30
PHASE2 = 30


def signal(x, q=Q):
    """Exact copy of the server's reconciliation hint."""
    x %= q
    c = x - q if x > q // 2 else x
    return 0 if -q // 4 <= c <= q // 4 else 1


def solve_pow(chal, bits=4):
    i = 0
    while True:
        x = f"{i:x}"
        if hashlib.sha256((chal + x).encode()).hexdigest().startswith("0" * bits):
            return x
        i += 1


class Conn:
    def __init__(self, host, port, timeout=60):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.f = self.sock.makefile("rwb")

    def recv(self):
        line = self.f.readline()
        if not line:
            raise EOFError("server closed the connection")
        return line.decode(errors="replace").rstrip("\r\n")

    def send(self, line):
        self.f.write((line + "\n").encode())
        self.f.flush()

    def close(self):
        try:
            self.f.close()
        finally:
            self.sock.close()


def encode_flat(flat):
    raw = b"".join(int(v).to_bytes(4, "big") for v in flat)
    return base64.b64encode(raw).decode()


def diag_flat(t):
    return [t if i == j else 0 for i in range(N) for j in range(N)]


def pair_flat(t, r):
    flat = [0] * (N * N)
    for i in range(N):
        if i == r:
            flat[r * N + r] = t
        else:
            flat[i * N + r] = t   # t * s[r]
            flat[i * N + i] = t   # t * s[i]
    return flat


def parse_vector(line, count):
    raw = base64.b64decode(line.split("=", 1)[1].strip(), validate=True)
    if len(raw) != 4 * count:
        raise ValueError(f"bad length {len(raw)}")
    return [int.from_bytes(raw[4 * i:4 * i + 4], "big") for i in range(count)]


def aes_open(key, sealed):
    nonce, ct = sealed[:12], sealed[12:]
    if AESGCM is not None:
        return AESGCM(key).decrypt(nonce, ct, None)
    c = AES.new(key, AES.MODE_GCM, nonce=nonce)
    return c.decrypt_and_verify(ct, b"")


def session(c, flat, used):
    """Send one matrix, return the 64 signal bits."""
    while True:
        t = secrets.randbelow(Q - 1) + 1
        if t not in used:
            used.add(t)
            break
    assert c.recv().startswith("send pA")
    c.send(encode_flat(flat(t)))
    line = c.recv()
    if not line.startswith("sig = "):
        raise RuntimeError(f"expected sig, got {line!r}")
    bits = [int(ch) for ch in line.split("=", 1)[1].strip()]
    c.recv()  # tag, not needed
    return t, bits


def collect(c, flat_builder, count, used):
    qs = []
    for _ in range(count):
        qs.append(session(c, flat_builder, used))
    return qs


def abs_candidates(qs, i, lo, hi):
    """Values v in [lo,hi] whose signal bits match coordinate i; expect {+m,-m}."""
    obs = tuple(bits[i] for _, bits in qs)
    cand = [v for v in range(lo, hi + 1)
            if tuple(signal(t * v) for t, _ in qs) == obs]
    return cand


def check_b(M, b, s):
    diff = [(b[i] - sum(M[i * N + j] * s[j] for j in range(N))) % Q
            for i in range(N)]
    centered = [d - Q if d > Q // 2 else d for d in diff]
    return all(d % 2 == 0 and abs(d) <= 2 * BOUND for d in centered), centered


def main():
    c = Conn(HOST, PORT)
    print(c.recv())                                   # banner
    print(f"[*] {c.recv()}")                          # pow description
    chal = c.recv().split("=", 1)[1].strip()
    c.send(solve_pow(chal))
    if c.recv() != "ok":
        raise SystemExit("[-] PoW rejected")

    n = int(c.recv().split("=", 1)[1])
    q = int(c.recv().split("=", 1)[1])
    if (n, q) != (N, Q):
        raise SystemExit(f"[-] unexpected params N={n} Q={q}")
    M = parse_vector(c.recv(), N * N)
    b = parse_vector(c.recv(), N)
    flag_hex = c.recv().split("=", 1)[1].strip()
    sessions = int(c.recv().split("=", 1)[1])
    print(f"[*] captured M, b, sealed flag ({len(flag_hex)//2} B), sessions={sessions}")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "capture.json"), "w") as fh:
        json.dump({"N": n, "Q": q, "M": M, "b": b, "flag": flag_hex}, fh)

    if sessions < PHASE1 + PHASE2:
        raise SystemExit("[-] not enough sessions")

    used = set()

    # ---- phase 1: magnitudes -------------------------------------------------
    p1 = collect(c, diag_flat, PHASE1, used)
    mags, bad = [], []
    for i in range(N):
        cand = abs_candidates(p1, i, -BOUND, BOUND - 1)
        mag = max(abs(v) for v in cand)
        if any(abs(v) != mag for v in cand):
            bad.append((i, cand))
        mags.append(mag)
    if bad:
        print(f"[-] phase 1 ambiguous for {len(bad)} coords, e.g. {bad[0][:1]}")
        return 1
    print(f"[*] magnitudes recovered (|s| max = {max(mags)})")

    r = max(range(N), key=lambda i: mags[i])
    if mags[r] == 0:
        print("[!] secret is the zero vector")
        s = [0] * N
    else:
        # ---- phase 2: signs relative to s[r] --------------------------------
        p2 = collect(c, lambda t: pair_flat(t, r), PHASE2, used)
        s = [0] * N
        s[r] = mags[r]
        for i in range(N):
            if i == r or mags[i] == 0:
                continue
            cand = abs_candidates(p2, i, -2 * BOUND, 2 * BOUND)
            w = max(abs(v) for v in cand)
            if w == mags[r] + mags[i]:
                s[i] = mags[i]          # same sign as s[r]
            elif w == abs(mags[r] - mags[i]):
                s[i] = -mags[i]         # opposite sign
            else:
                print(f"[-] sign ambiguity at coord {i}: |sum|={w}, "
                      f"|s[r]|={mags[r]}, |s[i]|={mags[i]}")
                return 1
        print("[*] relative signs recovered")

    # ---- global sign + decrypt ----------------------------------------------
    for cand in (s, [-x for x in s]):
        ok, centered = check_b(M, b, cand)
        if ok:
            print("[*] b-check passed; secret confirmed")
            canon = ",".join(str(v) for v in cand).encode()
            key = hashlib.sha256(canon).digest()
            flag = aes_open(key, bytes.fromhex(flag_hex))
            print(f"[+] FLAG: {flag.decode(errors='replace')}")
            c.send("exit")
            c.close()
            return 0

    print("[-] neither global sign satisfies b = M*s + 2e; capture saved")
    c.close()
    return 1


if __name__ == "__main__":
    sys.exit(main())
