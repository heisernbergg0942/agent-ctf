---
name: ctf-crypto-rsa-coppersmith-hastad
description: Use when RSA leaks a prime or has low-exponent broadcasts.
---
# Coppersmith (partial p) + Hastad (low-e broadcast)

Proven on: CNCC TwinPolaroids.

## Coppersmith — recover p from leaked high half
When you know the top ~half of a 512/1024-bit prime (e.g. from a leak), recover
the full prime even without the LSBs:
```python
# sage
p_high = ...  # known high bits shifted to the right bit positions
p = p_high + small
x = PolynomialRing(Zmod(n), 'x').gen()
f = p_high + x          # p_high = (p >> k) << k, solve small root
roots = f.small_roots(X=2^k, beta=0.4)  # k ~ leaked bit count
```

## Hastad — decrypt with a small public exponent
Given `e` ciphertexts of the SAME plaintext under `e` different moduli,
CRT-combine into `P = m^e mod N` (product of all moduli), then take the integer
`e`-th root:
```python
from sympy import integer_nthroot, crt
P = crt([n1, n2, n3], [c1, c2, c3])[0]
m, ok = integer_nthroot(P, e)   # ok True => recovered plaintext
```

## When to suspect
- “Leaked” half of a prime / partial key in the challenge text.
- 3 identical short ciphertexts with tiny `e=3`.

## Pitfall
- Coppersmith needs natively the correct bit width for the known part; tune
  `X` and `beta`.
- Recover the AES key from RSA first, then use it to decrypt the payload/CTR
  before dealing with the broadcast section.
