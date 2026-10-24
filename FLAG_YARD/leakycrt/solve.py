"""leakycrt - a half-finished CRT signature leaks a factor of n.

setup.py computes only the mod-p (and mod-q) halves of an RSA-CRT signature:

    s1 = pow(h, dp, p)      dp = d mod (p-1),  h = sha256(b'an arbitrary message')
    s2 = pow(h, dq, q)

By Fermat, s1 == h^d (mod p), so s1^e == h^(dp*e) == h (mod p) -- while the same value is NOT
congruent to h modulo q.  Hence p divides (s1^e - h):

    p = gcd(pow(s1, e, n) - h, n)

and symmetrically q = gcd(pow(s2, e, n) - h, n).  Each half leaks its own prime independently --
two separate factor recoveries, which is a free cross-check.  Then d = inverse(e, (p-1)*(q-1)) and
m = c^d mod n.

Usage: python3 solve.py [out.txt]
"""
import re
import sys
from hashlib import sha256
from math import gcd

from Crypto.Util.number import inverse, long_to_bytes

SRC = sys.argv[1] if len(sys.argv) > 1 else "out.txt"
txt = open(SRC, encoding="utf-8", errors="replace").read()

n = int(re.search(r"^n = (\d+)", txt, re.M).group(1))
e = int(re.search(r"^e = (\d+)", txt, re.M).group(1))
c = int(re.search(r"^c = (\d+)", txt, re.M).group(1))
msg = eval(re.search(r"^msg = (b'.*?')", txt, re.M).group(1))
s1 = int(re.search(r"^s1 = (\d+)", txt, re.M).group(1))
s2 = int(re.search(r"^s2 = (\d+)", txt, re.M).group(1))

print(f"[*] n = {n.bit_length()} bits, e = {e}, msg = {msg!r}")
h = int.from_bytes(sha256(msg).digest(), "big")

# --- factor from each half independently ---
p = gcd(pow(s1, e, n) - h, n)
q = gcd(pow(s2, e, n) - h, n)
print(f"[*] gcd(s1^e - h, n) = {p if 1 < p < n else 'trivial'}")
print(f"[*] gcd(s2^e - h, n) = {q if 1 < q < n else 'trivial'}")

# the two halves must give the two complementary factors
if p * q != n:
    p, q = (p, q) if p * q == n else (q, p)
assert p * q == n, "the two half-signatures did not yield complementary factors"
assert p != q
print(f"[+] n factored: both halves agree, p*q == n  (independent recoveries)")

# --- the relations that justify the factorisation ---
assert pow(s1, e, p) == h % p, "s1 relation does not hold mod p"
assert pow(s2, e, q) == h % q, "s2 relation does not hold mod q"
print("[+] verified s1^e == h (mod p) and s2^e == h (mod q)")

d = inverse(e, (p - 1) * (q - 1))
m = pow(c, d, n)
raw = long_to_bytes(m)
assert pow(m, e, n) == c, "decryption does not round-trip"
print(f"[*] decrypted: {raw!r}")
m2 = re.search(rb"[A-Za-z0-9_]*\{[^}]*\}", raw)
print(f"[+] FLAG: {m2.group(0).decode() if m2 else raw}")
