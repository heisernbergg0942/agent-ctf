# Secret Sum

## Category
Crypto

## Summary
"Help me find the vulnerability in my secure sum" — the vulnerability is that `server.py` **publishes
`p` and `q`** (hence `n` and `φ`), while the flag's inner part is encoded as a *sum*:

```python
flag = flag.strip(b"FlagY{").strip(b"}")          # <- braces removed BEFORE encoding
bag  = int_to_ternary(bytes_to_long(flag))        # ternary digits 0..2, MSB first
s = 1
for i in range(length):
    s = s * pow(g, bag[i] * A[i], n**2) % n**2    # g = 2
# published: p, q, gA[i] = g^{A[i]} mod n^2, s
```

With `φ` known, every `x^φ ≡ 1 (mod n)`, i.e. lies in `1 + nℤ`, where Paillier's L-function

```
L(y) = (y - 1) / n            L(y·z) ≡ L(y) + L(z)   L(y^a) ≡ a·L(y)   (mod n)
```

linearises the encoding. Setting `u_i = L(gA_i^φ) mod n` and `V = L(s^φ) mod n`:

```
sum_i bag[i]·u_i ≡ V   (mod n)
```

One modular equation, 126 unknowns in `{0,1,2}`, weights 2048-bit ⇒ **density ≈ 0.062** — a
low-density knapsack, i.e. an LLL problem.

## Steps
1. Parse `p, q, gA[], s`; `n = p·q`, `φ = (p−1)(q−1)`, `mod = n²`.
2. `w = L(2^φ)`, `u_i = L(gA_i^φ)`, `V = L(s^φ)` — all mod `n` (each L-argument is asserted `≡ 1 mod n`).
3. Center: `c_i = bag_i − 1 ∈ {−1,0,1}`, target `T = V − Σu_i (mod n)`.
4. Kannan embedding + LLL (fpylll): basis rows `(e_i·K | u_i | 0)` for each item, `(0 | n | 0)`, and a
   target row `(0 | T | 1)`. The lattice contains `±(K·c | 0 | −1)` — astronomically shorter than
   anything else — so LLL returns `c` directly; recover `c_i = ±v_i / K` and accept only after
   checking `Σ c_i u_i ≡ T (mod n)`. `K = 1` sufficed here.
5. `flag_int = Σ bag_i·3^(L−1−i)` → bytes → the flag's **inner** part (the braces were stripped, so
   put them back).
6. Verify three ways: digits re-encode to the same ternary string; the L-function relation holds; and
   the decisive one — **rebuild the published `s`**: `Π gA_i^bag_i mod n² == s` → True.

## Reproduce
```bash
cd FLAG_YARD/Secret\ Sum
pip install --user --break-system-packages fpylll cysignals   # fpylll alone fails to import
python3 solve_secret_sum.py --selftest    # synthetic 126-item knapsack, known bag -> validates the embedding
python3 solve_secret_sum.py               # real data -> flag
```

## Flag
```
FlagY{p0w3r5_70_l1n34r_f0r_lll!}
```

## Notes / pitfalls
* **The braces are stripped before encoding.** The recovered bytes are `p0w3r5_70_l1n34r_f0r_lll!`,
  *not* a `FlagY{...}` string — my first shape check wrongly demanded the braces and reported
  "unexpected plaintext shape" on a correct recovery. Wrap, don't reject.
* **Self-test the embedding.** My first embedding was wrong in the *sign/divisibility* handling
  (`±(K·c | 0 | −1)`), not in the lattice: the synthetic self-test caught it immediately. A knapsack
  lattice is cheap to test and silent when broken.
* **Verify with a different route than you extracted with.** The L-function relation is what the solve
  *used*; rebuilding `s` from the published `gA` values is an independent identity on the recovered
  digits and is the check that actually closes the challenge.
* `fpylll` needs `cysignals` (import fails with `No module named 'cysignals'` otherwise), and its
  default double-precision GSO struggles when a basis mixes 1s with thousands-of-bits columns — if a
  reduction looks wrong, scale the small block (`K`) or use `float_type="mpfr", method="proved"`.
* The `L()` helper asserts its argument is `1 mod n`: if that fires, the element is not in the
  principal subgroup, i.e. an exponent/φ mistake upstream.
* Both `p` and `q` being published is the whole bug: with `φ` the "secure sum" becomes linear.
