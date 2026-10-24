"""RSA-Basics - three sub-challenges against the live service.

1) n and phi(n):        s = n - phi + 1 = p + q; solve x^2 - s*x + n = 0 -> p, q.
2) n and K*phi(n):      m = K*phi is a multiple of lambda(n), so a^m == 1 (mod n).  Write
                        m = 2^r * d (d odd); for a random base a, x = a^d then square until a
                        non-trivial square root of 1 appears (x^2 == 1, x != +-1): then
                        gcd(x-1, n) is a factor.
3) decryption oracle:   enc = m^e.  Ask the oracle to decrypt enc*2^e = (2m)^e; it returns
                        2m mod n, so m = result * inverse(2, n) mod n.  (The service refuses
                        only target == enc, and 2^e != 1 mod n.)

Usage: python3 solve.py [host] [port]
"""
import sys
from math import gcd, isqrt

from Crypto.Util.number import inverse
from pwn import context, remote

context.log_level = "error"


def factor_from_phi(n, phi):
    s = n - phi + 1                     # = p + q
    disc = s * s - 4 * n
    r = isqrt(disc)
    assert r * r == disc, "discriminant is not a perfect square"
    p, q = (s + r) // 2, (s - r) // 2
    assert p * q == n and p > 1 and q > 1
    return p, q


def factor_from_phi_multiple(n, m):
    """m is a multiple of lambda(n): find a non-trivial square root of 1 mod n."""
    d = m
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    print(f"    m = 2^{r} * d (odd part {d.bit_length()} bits)", flush=True)
    a = 2
    while True:
        x = pow(a, d, n)
        if x not in (1, n - 1):
            for _ in range(r):
                y = x * x % n
                if y == 1:
                    p = gcd(x - 1, n)
                    if 1 < p < n:
                        return p, n // p
                    break
                if y == n - 1:
                    break
                x = y
        a += 1
        if a > 200:
            raise RuntimeError("no factor found in 200 bases")


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "tcp.flagyard.com"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 28266
    io = remote(host, port)
    print("=" * 60, flush=True)
    print(io.recvuntil(b"Challenge 1", timeout=25).decode(errors="replace").strip(), flush=True)

    # --- challenge 1: n + phi ---
    io.recvuntil(b"n = ")
    n = int(io.recvline().strip())
    io.recvuntil(b"phi = ")
    phi = int(io.recvline().strip())
    print(f"[1] n={n.bit_length()}b phi={phi.bit_length()}b", flush=True)
    p, q = factor_from_phi(n, phi)
    print(f"[1] p={p} \n[1] q={q}", flush=True)
    io.recvuntil(b"input factors")
    io.sendline(str(p).encode())
    io.sendline(str(q).encode())
    print("[1] sent factors:", flush=True)
    print(io.recvuntil(b"Challenge 2", timeout=25).decode(errors="replace").strip(), flush=True)

    # --- challenge 2: n + multiple of phi ---
    io.recvuntil(b"n = ")
    n2 = int(io.recvline().strip())
    io.recvuntil(b"phi = ")
    m2 = int(io.recvline().strip())
    print(f"[2] n={n2.bit_length()}b multiple={m2.bit_length()}b", flush=True)
    p2, q2 = factor_from_phi_multiple(n2, m2)
    print(f"[2] p={p2} \n[2] q={q2}", flush=True)
    io.recvuntil(b"input factors")
    io.sendline(str(p2).encode())
    io.sendline(str(q2).encode())
    print("[2] sent factors:", flush=True)
    print(io.recvuntil(b"Challenge 3", timeout=25).decode(errors="replace").strip(), flush=True)

    # --- challenge 3: decryption oracle (blinding) ---
    io.recvuntil(b"n = ")
    n3 = int(io.recvline().strip())
    io.recvuntil(b"encryption result = ")
    enc = int(io.recvline().strip())
    e = (1 << 16) + 1
    target = enc * pow(2, e, n3) % n3
    assert target != enc
    io.sendline(str(target).encode())
    io.recvuntil(b"decryption result = ")
    res = int(io.recvline().strip())
    msg = res * inverse(2, n3) % n3
    print(f"[3] n={n3.bit_length()}b enc={enc}\n[3] blinding target sent, got 2m -> m={msg}", flush=True)
    assert pow(msg, e, n3) == enc % n3, "blinding check failed"
    assert msg != enc
    io.sendline(str(msg).encode())

    out = io.recvall(timeout=25).decode(errors="replace")
    print("=" * 60, flush=True)
    print(out.strip(), flush=True)


if __name__ == "__main__":
    main()
