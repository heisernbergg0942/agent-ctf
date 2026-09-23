# Square Pea

## Category
Crypto (FlagYard, easy, 100 pts) — `n = p²·q` with a discrete log hidden as `c = e^flag mod n`

## Summary
`SquarePea.zip` ships a single `challenge.py` whose docstring already contains the instance output
(n, c, h1, h2); there is no service, so the solve is fully offline. The riddle "What do you call a pea
squared?" is literal: the modulus is **p²·q**. That single fact breaks the challenge twice over.

```python
flag = bytes_to_long(b'FlagY{...}')
p, q = getPrime(256), getPrime(256)
n = p**2 * q
e = 0x10001
c  = pow(e, flag, n)          # NOTE: base e, exponent flag  ->  a DISCRETE LOG, not RSA
h1 = pow(p+q, e, n)
h2 = pow(p-q, e, n)
```

**1. Factoring `n = p²·q` from h1, h2.** Reduced modulo `p`, `p+q ≡ q` and `p−q ≡ −q`, so with `e` odd
`h1 ≡ q^e` and `h2 ≡ −q^e`, hence `h1 + h2 ≡ 0 (mod p)` and:

```
p = gcd(h1 + h2, n)        q = n // p²
```

(Equivalently `gcd(h1 − h2, n) = p²`, because every odd-`k` binomial term of the difference carries
`p^(e−k)` with `e−k ≥ 2` — two independent routes to the same factor.)

**2. Discrete log in `Z/p²`.** The flag is only 24 chars ≈ 192 bits, so `flag < p` holds. In the unit
group, `e^(p−1) = 1 + p·a (mod p²)` and `(1 + p·a)^flag = 1 + p·a·flag (mod p²)` — the binomial
collapses — so with `b = (c^(p−1) − 1)/p`:

```
flag = b · a⁻¹  (mod p),     a = (e^(p−1) − 1)/p  (mod p)
```

i.e. the hard-looking DLP becomes one modular inverse because the modulus is a **square**.

## Steps
1. Factor: `p = gcd(h1+h2, n)`, `q = n // p²`, assert `p²·q == n`.
2. `a = (e^(p−1) − 1)/p`, `b = (c^(p−1) − 1)/p` (both taken mod `p²` then divided by `p`).
3. `flag = b · a⁻¹ mod p`; `long_to_bytes(flag)`.

## Reproduce
```bash
python3 "/home/kali/Documents/CTF-SanBox/FLAG_YARD/SqarePea/solve_squarepea.py"
# driven through the local HexStrike server:
python3 scripts/hexstrike_cmd.py "cd '/home/kali/Documents/CTF-SanBox/FLAG_YARD/SqarePea' && python3 solve_squarepea.py"
```

## Verification
All checks printed by the solver, on the exact numbers shipped in `challenge.py`:
* `p²·q == n` **True**; `p`, `q` prime **True**.
* `pow(e, flag, n) == c` **True** — re-derives the given ciphertext, so the recovered exponent is the
  one that produced it (the strongest available proof for a DLP).
* `pow(e, flag, p²) == c mod p²` **True** and `(1 + p·a)^flag ≡ c^(p−1) (mod p²)` **True**.
* Decoded bytes are a well-formed `FlagY{...}` whose inner length (24) equals the placeholder length
  `FlagY{????????????????????????}` in the shipped source.
* Cross-check: an independent public record of this lab challenge lists the same flag.

## Flag
`FlagY{6355e6f764f00847af6befe1}`
