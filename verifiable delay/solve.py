#!/usr/bin/env python3
"""
Verifiable Delay (Wesolowski VDF) forgery.

The server proves result = g^T mod n (T = 2^(2^256)) via Wesolowski's
proof of exponentiation: given a random prime challenge l, it reveals
proof = g^floor(T/l), and r = T mod l, satisfying:

    result == proof^l * g^r (mod n)

Trick: we never need to know phi(n) or T directly. We just need a second
pair (h, pi) satisfying the SAME identity for the same l, r, with h !=
result and pi != proof.

Since l is prime (virtually always odd -- only l=2 breaks this), pick:

    h  = -result  (mod n)   =  n - result
    pi = -proof   (mod n)   =  n - proof

Then pi^l = (-proof)^l = -(proof^l)  (l odd)
so   pi^l * g^r = -(proof^l * g^r) = -result (mod n) = h.  QED.

No factoring, no discrete logs, no brute force needed.
"""
import re
from pwn import remote

HOST = "tcp.flagyard.com"
PORT = 21453


def main():
    io = remote(HOST, PORT)

    line = io.recvline().decode()
    n = int(re.search(r"modulus is (\d+)", line).group(1))

    line = io.recvline().decode()
    result = int(re.search(r"== (-?\d+)", line).group(1))

    h = (n - result) % n
    assert h != result
    io.sendline(str(h).encode())

    line = io.recvline().decode()
    l = int(re.search(r"my challenge is (\d+)", line).group(1))
    print("l =", l, "odd:", l % 2 == 1)

    line = io.recvline().decode()
    proof = int(re.search(r"the correct proof is (-?\d+)", line).group(1))

    pi = (n - proof) % n
    assert pi != proof
    io.sendline(str(pi).encode())

    out = io.recvall(timeout=10).decode(errors="replace")
    print(out)


if __name__ == "__main__":
    main()
