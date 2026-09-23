# hex-hex

## Category
Crypto (FlagYard, easy, 120 pts) — RSA with scrambled CRT exponents (`hexchall.zip` → `chall.py`, `output.txt`)

## Summary
`chall.py` builds a normal RSA key (e = 127, 512-bit p and q) and then **"hexes" the CRT exponents
with a secret random permutation of the 16 hex characters**:

```python
sigma = a secret permutation of "0123456789abcdef"
hexed(v) = "".join(sigma[c] for c in format(v, "0128x"))     # digit-by-digit substitution
output:  n, e, hexed(dp), hexed(dq), ct = m^e mod n          # m = random pad || flag
```

The exponents are still recoverable because of the CRT identities
`e·dp − 1 = k(p−1)` and `e·dq − 1 = j(q−1)` with `1 ≤ k, j < e`. Eliminating p and q
(multiply the first by q, the second by p, and use `p·q = n`) leaves an equation containing only the
unknown exponents, the tiny k, j and the **known** n:

```
(e·dp + k − 1) · (e·dq + j − 1)  =  k · j · n
```

**Flag (this instance): `FlagY{h3x_subst1tut10n_c4nt_h1de_crt_3xp0n3nts}`**

## Steps

1. **Pin (k, j) in one shot.** Reduce the CRT identities mod e = 127 (where e ≡ 0):
   `k(p−1) ≡ −1` → `p ≡ 1 − k⁻¹ (mod 127)`, likewise `q ≡ 1 − j⁻¹`, and `p·q ≡ n (mod 127)`.
   So for each k ∈ [1,126] there is **at most one** j — 124 candidates instead of 126²:
   ```python
   x = (1 - pow(k, -1, 127)) % 127          # p mod 127
   y = (n % 127) * pow(x, -1, 127) % 127    # q mod 127
   j = pow((1 - y) % 127, -1, 127)          # q == 1 - j^-1  ->  j == inverse(1 - y)
   ```
2. **Peel the substitution digit by digit.** Walk the hex strings from the **least significant**
   digit, assigning the unknown permutation symbol by symbol (it is a bijection on the 16 hex
   characters). At depth t the low t digits determine `dp mod 16^t` and `dq mod 16^t`, so the
   identity above must hold modulo `16^t`:
   ```python
   ((e*dp_t + k - 1) * (e*dq_t + j - 1)) % 16**t == (k*j*n) % 16**t
   ```
   Each extra digit adds 4 bits of constraint against 4 bits of new digit freedom per string, so
   wrong assignments die within a few digits and the correct one is unique.
3. **Factor and decrypt.** On a full match, `p = (e·dp + k − 1)/k`; check `p | n`, then
   `d = e⁻¹ mod φ(n)`, `m = ct^d mod n` → the flag sits in the low bytes, after the random pad.

Found with **k = 48, j = 38** in 0.2 s.

## Verification
| check | result |
|---|---|
| `p * q == n` | **True** — the recovered prime is a real factor |
| `(e·dq + j − 1) / j == q` | **True** — the second prime independently checks out |
| recovered substitution | 16 symbols, **bijective** ✓ |
| `e·dp % (p−1) == 1`, `e·dq % (q−1) == 1` | **True** — the exponents are genuine CRT inverses |
| decryption | 127 bytes, `FlagY{h3x_subst1tut10n_c4nt_h1de_crt_3xp0n3nts}` in the low bytes (random pad before it, as `chall.py` builds it) |
| **second decryption path** | `ct^dp mod p`, `ct^dq mod q` + CRT recombination equals the `ct^d mod n` result → the two paths agree byte-for-byte |

## Reproduce
```bash
cd FLAG_YARD/Hex_Hex
python3 solve_hexhex.py            # writes nothing, prints the flag and all checks
python3 selftest_hexhex.py 64      # (optional) build a synthetic instance and re-derive it
python3 diag_hexhex.py 256         # synthetic instance + stage-by-stage diagnostics
```
Shipped artifacts: `extracted/src/hexchall/{chall.py,output.txt}`; mirror copies in `extracted/`.

## Lessons from building it
- **Validate the algebra on a synthetic instance first.** `diag_hexhex.py` builds a key with a known
  σ and showed the DFS was right but my mod-127 filter was wrong — I had written `j = (1 − y)`
  where the derivation actually needs `j = inverse(1 − y)`; the wrong form survived the sanity checks
  and cost a full failed run of the real target.
- Do not loop over all 126² (k,j) pairs: the mod-e reduction collapses it to ≤126, and the DFS is
  then milliseconds. The naive loop also *appeared* to work (it returned "no solution" fast) because
  the erroneous filter killed the correct branch early.

## Techniques
`PermutedHexDigitRecovery` (substitution cipher on a numeric representation) ·
`RsaCrtExponentRelation` (`e·dp − 1 = k(p−1)`) · `ModulusReductionToPinCRTCoefficients` ·
`DigitWiseDFSWithModularPruning` (µltiplication identity modulo 16^t).

## Flag
FlagY{h3x_subst1tut10n_c4nt_h1de_crt_3xp0n3nts}
