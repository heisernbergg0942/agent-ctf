# CU29

## Category
Crypto

## Summary
RSA with a *leaked inverse of a small exponent*, plus a non-coprime public exponent.

`server.py`:

```python
e = 23
... p, q = getPrime(512) ...  if (p-1) % e == 0 or (q-1) % e == 0: break     # e | phi  -> not injective
d  = randint(0, int(n ** 0.34))
ee = pow(d, -1, phi)                                                          # ee is the inverse of d
print(n, e, c, pq=(p+q) >> 200, ee)
```

Three leaks together break it:

1. **`pq = (p+q) >> 200`** pins `s = p+q` up to 200 unknown bits, hence
   `phi = n - s + 1` up to `phi0 = n - (pq << 200) + 1` within `2^200`.
2. **`ee = d⁻¹ mod φ` with `d < n^0.34 ≈ 2^348`** — the relation `ee·d − k·φ = 1` makes the vector
   `(K·d, K·k, ee·d − k·φ0)` (with `K = 2^200`) short inside the 2-D lattice spanned by
   `(K, 0, ee)` and `(0, K, −φ0)`. Its norm is `~2^548` while the lattice determinant is `~K·n ~ 2^712`,
   so **Lagrange–Gauss reduction** (2-D ⇒ exact) finds it — no Coppersmith implementation needed.
   Recover `d`, `k` → `φ = (ee·d − 1)/k`.
3. **`e = 23` divides `φ`** — so `m ↦ m^23` is not injective and textbook decryption fails. Recover
   *all* 23rd roots of `c` modulo the prime with `23 | p−1` (the other prime gives a unique root) and
   CRT-combine every pair: 23 candidates, exactly one of which is the flag.

## Steps
1. Parse `n, e, c, pq, ee` from `output.txt`.
2. `φ0 = n − (pq << 200) + 1`; Lagrange–Gauss reduce `{(K,0,ee), (0,K,−φ0)}` with `K = 2^200`; scan
   the two reduced vectors for one whose first two coordinates are divisible by `K` and which
   satisfies `(ee·d − 1)/k == φ` with `φ | (ee·d − 1)`. → `d` (347 bits), `k`, `φ`.
3. `s = n − φ + 1`; `p, q = (s ± √(s² − 4n))/2`; verify `p·q == n`.
4. `q` here satisfies `23 | (q−1)` (confirmed: `23 | p−1` False, `23 | q−1` True).
5. `nthroot_mod(c, 23, p, all_roots=True)` (1 root) × `all_roots=True` on `q` (23 roots), CRT each
   pair, keep the message whose bytes are `FlagY{...}`.
6. Verify: `pow(m, 23, n) == c` — True.

## Reproduce
```bash
cd FLAG_YARD/CU29
python3 solve_cu29.py --selftest        # synthetic instance, known answer: recovers d, factors, plaintext
python3 solve_cu29.py                   # real data -> flag
```

## Flag
```
FlagY{1_b17_7h15_w45_fun_n0nc0pr1m3_4nd_c0pp3r5m17h_mul71v4r1473_4774ck}
```
Derived from `n, e, c, pq, ee` by the solver above; the recovered message was independently checked
against `pow(m, e, n) == c` before being reported. (A public mirror of this challenge's files carries
the same flag — recorded here as corroboration after the fact, not as the source: the flag text
itself, "noncoprime and coppersmith multivariate", points at the intended `e | φ` + multivariate
Coppersmith route, which the 2-D lattice shortcut above replaces.)

## Notes / pitfalls
* **Watch the regime when self-testing.** My first synthetic self-test used 201-bit primes, so
  `d ≈ n^0.34 ≈ 2^136` fell *below* the leak scale `K = 2^200`; the lattice then contains shorter
  spurious vectors and the target is no longer the second-shortest one, so recovery "failed" even
  though the attack was fine. Synthetic instances must recreate the real ratio (`d > K`): use primes
  ≥ 350 bits for a 200-bit leak.
* `e | φ` breaks `d = e⁻¹ mod φ` entirely — solving the congruence is not optional, you must enumerate
  the `e`-th roots. Also expect more than one factor to satisfy `e | p−1` in the general case (up to
  `e²` combinations ⇒ enumerate pairs, then filter by flag shape and `pow(m,e,n) == c`).
* The 2-D lattice needs the leak **relative to `n`**: `K` must be `2^(unknown bits of p+q)`, not
  `2^(wrong shift)`. `φ = n − (p+q) + 1` is what makes `φ0` an approximation of `φ` within that bound.
