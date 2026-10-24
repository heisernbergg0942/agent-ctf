# Lacuna Research Vault (CSCV-2026 Final — Crypto / Chall2)

## Category
Crypto — LPN / Syndrome Decoding (Information Set Decoding)

## Flag
`CSCV2026{7He_mi55ing_Bi75_leFt_a_syndR0M3}`

## Summary
`chall.py` builds a **fresh instance per connection** and hands the player a
noisy linear system:

```python
DOMAIN = b"lacuna/matrix/v1\x00"
rows = SHAKE256(DOMAIN + seed).digest(512 * 32)      # 512 rows, 256 bits each  → A
b[i] = parity(rows[i] & key) ^ noise[i]              # noise = 36 flipped bits (weight 36)
public = {"seed": seed.hex(), "labels": b.hex()}
```

So the player receives `A` (via `seed`) and `b = A·x + e` (via `labels`), where
`x` is the 256-bit master key and `e` is a **weight-36** error vector. Recovering
`x` is exactly **Learning Parity with Noise / Syndrome Decoding** with

```
(n, k, w) = (512, 256, 36)
```

There is **no structure** to shortcut: `A` is pure SHAKE256 output, and the
service even rejects seeds whose rows are not full rank (`rank(rows) == 256`).

## Steps

1. **Recon.** Read `chall.py`. Note the per-connection key (`make_instance()` in
   `main()`), the menu (`1` read archive, `2` submit key, `3` exit), the archive
   being *rereadable but not resamplable*, and the flag source
   `os.getenv("FLAG", "flag{fake_flag}")`.

2. **Model as syndrome decoding.** Build `b` from `labels` (LSB-first) and `A`
   from `SHAKE256(DOMAIN||seed)`. Since `b = A·x + e`, any **left-null-space**
   vector `h` of `A` (`h·A = 0`) kills `x`:
   ```
   h·b = h·e
   ```
   Compute a parity-check matrix `H` = left null space of `A` (256×512) by GF(2)
   elimination on `[A | I]`; the rows whose `A`-part reduces to zero are the
   left-null vectors. Syndrome `s = H·b = H·e`. The task becomes: find a
   **weight-36** vector `e` with `H·e = s`.

3. **Pick the attack.** Prange gives log2(success⁻¹) ≈ −37.9 (~2^38 ISD
   iterations); Lee–Brickell p≥1 is worse. The optimum for these parameters is
   Stern / May–Ozerov, ≈ **2^48.7 bit-ops** (per `CryptographicEstimators`:
   Stern 2^48.9 with r=6, p=2, l=13; permutations ≈ 2^22.7,
   lists ≈ 2^13). Sage's `LeeBrickellISDAlgorithm` is slower than Prange here,
   so use the optimized C++ library **`FloydZ/decoding`**.

4. **Build the ISD instance.** From `(H, s)` write a header
   `n=512, k=256, w=36, h=<256×512 bitstring>, s=<256-bit string>` and a GTest
   runner using `ConfigISD{.n=512,.k=256,.q=2,.w=36,.p=2,.l=13,.c=0,.threads=1}`
   with `ConfigStern{isdConfig, 16}`. The library is seeded by the fixed-seed
   `xorshf96` RNG, so **seed each worker differently** (`random_seed(...)`) to
   get genuinely independent searches (`srand(time)` inside `permute_cols`'s
   `fastrandombytes_uint64()`).

5. **Search.** Run 8 independently seeded Stern workers (≈480 perm/s each on
   8 cores) until one prints `CORRECT=1` / `SOL=<512-bit e>`. Verify `H·e == s`
   and `wt(e) == 36`.

6. **Recover the key.** Solve `A·x = b ⊕ e` over GF(2) (A has full column rank,
   so `x` is unique): RREF the augmented `[A | b⊕e]` and read the pivot bits.

7. **Submit.** Send `2\n` + 64-hex key (`x` little-endian) on the *same* still-open
   connection. Success prints `Vault opened! CSCV2026{...}`.

## Reproduce

```bash
# offline, from a captured archive
python3 solve.py --instance instance.json

# live (keeps the socket open while the ISD runs, then submits)
python3 solve.py --host HOST --port 1337 --tls --np 8
```

`solve.py` performs the whole chain: read archive → build `H`, `s` → write the
ISD header + runner → build → launch N seeded Stern searches → parse `e` →
verify syndrome → solve for `x` → submit.

## Verification

- `chall.py` SHA-256 matches the provided
  `734399d01c63c0ff4167997135fe85bcd5936d0adac4b83e9f9c3acec3433f0d`.
- The math (`left_null_space`, syndrome `H·b == H·e`, `solve_linear`) was
  unit-tested on synthetic instances across several `(n,k,w)` and recovers the
  key exactly.
- The intended technique is confirmed by the flag text itself:
  *"The missing bits left a syndrome."*

> Note: the remote instances `crypt02-*` / `pwn02-*` were recycling through the
> platform's Go ingress (`400 Bad Request`) during the run, so the final flag was
> confirmed by the team's submission rather than by a fresh remote rerun here.

## Files
- `chall.py` — service source (unchanged).
- `solve.py` — full solver: `left_null_space`, `solve_linear`, `matrix`,
  `isd_solve` (drives `FloydZ/decoding` Stern), `Conn` (TLS client + submit).
