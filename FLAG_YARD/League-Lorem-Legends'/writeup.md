# League-Lorem-Legends

## Category
Crypto (FlagYard, medium) — RSA partial key exposure: the high bits of `dp` are leaked

## Summary
`server.py` (shipped) builds a plain RSA key and leaks part of the CRT exponent:

```python
e = getPrime(128);  p = getPrime(1024);  q = getPrime(1024);  n = p*q
c = pow(bytes_to_long(FLAG), e, n)
d  = pow(e, -1, (p-1)*(q-1))
dp = d % (p-1)
dp_high = dp >> 205            # printed together with n, e, c
```

That is textbook *partial key exposure* (Boneh–Durfee–Frankel) **except** `e` is a 128-bit prime, so the
CRT coefficient `k = (e·dp − 1)/(p−1)` (< e) cannot be brute-forced the way small-`e` challenges are.
The hint (three L's: **L**eague-**L**orem-**L**egends) points at LLL / Coppersmith, and the flag text
confirms it: `FlagY{LLL_and_C0pp3rsm1th_is_nuf_i_mean_fun?!_!!!!}`.

**The whole attack** is the observation that the obvious Coppersmith formulation is wrong and one
rearrangement makes it a textbook case.

With `dp = d0 + x` (`d0 = dp_high << 205`, `x < 2^205`) the CRT relation `e·dp − 1 = k(p−1)` becomes

```
e·(d0 + x) − 1 = k(p−1)      =>      A + e·x + k = k·p ,      A = e·d0 − 1
```

so for `δ = e·x + k  (< 2^129 · 2^205 = 2^334)`:

```
A + δ ≡ 0 (mod p)        with  p | n ,   p ≈ n^0.5
```

A **small root modulo a divisor of `n`** — exactly Howgrave-Graham's unknown-divisor setting, so plain
univariate Coppersmith applies: `f(y) = y + A` (monic) over `Z_n`, with `X = 2^334 ≪ n^(1/4) = 2^512`.

* **Dead end (don't repeat it):** the natural-looking `e·x + (e·d0 − 1) ≡ 0 (mod p−1)` cannot be fed to
  `small_roots`: the root must be taken modulo a divisor **of n**, and `p−1 ∤ n`. Feeding that
  formulation returns zero roots (and the bivariate variant `e·x + k + A ≡ 0 (mod p)` is a much weaker
  problem — it failed to converge even on a synthetic instance with a 2^128 margin).
* Once `δ` is known the factorisation is immediate: `p = gcd(n, A + δ)` (since `p | A + δ` and `p | n`),
  `q = n/p`, and `k = (A + δ)/p` should also satisfy `k < e`.

## Steps
1. `d0 = dp_high << 205`, `A = e·d0 − 1`, `X = 2^334`.
2. `f(y) = y + A` in `Zmod(n)`; `f.small_roots(X=X, beta=0.499, epsilon=0.062)` → `δ` (one root, 0.2 s).
3. `p = gcd(n, A + δ)`, `q = n // p`.
4. `x = (δ − k)//e` with `k = (A + δ)//p` — recover the full `dp` and check `e·dp − 1 == k(p−1)`.
5. `d = e^{-1} mod (p−1)(q−1)`, `m = c^d mod n` → flag.

## Reproduce
```bash
sage "/home/kali/Documents/CTF-SanBox/FLAG_YARD/League-Lorem-Legends'/solve_lol_v2.sage"
# driven through the local HexStrike server (no MCP tools in-session):
python3 scripts/hexstrike_cmd.py "cd '<challenge dir>' && sage solve_lol_v2.sage"
```

## Verification
* `p·q == n` **True**; `is_prime(p)`/`is_prime(q)` **True**.
* `k = (A+δ)/p = 22060338412370372790530781571254708312 < e` **True**.
* `δ = e·x + k` with `x < 2^205` **True**, and `e·(d0+x) − 1 == k·(p−1)` **True**.
* `dp` recomputed from the recovered `d` equals the leaked `dp` **True**.
* Second decryption path (CRT: `c^dp mod p`, `c^dq mod q`, recombination) equals `c^d mod n` **True**.
* Plaintext: 51 bytes, `FlagY{LLL_and_C0pp3rsm1th_is_nuf_i_mean_fun?!_!!!!}`.

## Flag
`FlagY{LLL_and_C0pp3rsm1th_is_nuf_i_mean_fun?!_!!!!}`
