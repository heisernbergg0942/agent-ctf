# vinaigrette (AICA CTF 2026)

## Category
Cryptography — multivariate / UOV signature forgery

## Summary

The service is an **Unbalanced Oil and Vinegar (UOV)** signature scheme over
GF(13) with public map `D : F_13^56 -> F_13^24` given by 24 homogeneous quadratic
forms (`seal = s`, `digest = D(s)`), i.e. `m = 24` equations, `o = 24` oil
variables, `v = 56 - 24 = 32` vinegar variables. The desk is a **signing oracle**:
`seal` signs any label (`digest = SHAKE256("vinaigrette|"+msg)`, deterministic),
`order` hands out a fresh random digest `t*`, and `serve(ticket, seal)` accepts a
seal `s` with `D(s) == t*`.

The intended break is **UOV key recovery**: recover the 24-dimensional oil
subspace `O ⊂ F_13^56` (the common totally isotropic subspace of the 24 public
matrices), then forge a seal for any digest by solving a linear system in `O`.

This write-up documents a **complete, validated attack implementation** for
small instances plus the exact compute-bound final step for the live n=56/m=24
instance. **The final flag was not obtained**: the live instance needs the
Kipnis–Shamir search at `~q^(n-2m) = q^8 ≈ 8·10^8` random-matrix trials
(`~2·10^9` empirically), which is a multi-hour optimized computation that
exceeded this session's budget. No flag is fabricated.

## Steps (what was done / verified)

1. **Triage.** `{"cmd":"help"}` gives the full spec: field 13, digest_len 24,
   seal_len 56, `digest = SHAKE256('vinaigrette|' + msg)` (bytes ≥247 skipped,
   mod 13, first 24). Rate limit burst 1536 / 15 per s; faults close the session.

2. **Recover the public key `D` from the signing oracle.** Query ≥1653 seals
   (`(s, D(s))` pairs), then solve the linear system over GF(13) for the 1596
   quadratic coefficients + 56 linear + 1 constant per equation.
   - The pre-existing `public_matrices.npy` in the challenge dir was **wrong**
     (an off-by-factor-2 on off-diagonal coefficients; it reproduced 0/1800
     seals). Fixed in `fit_key.py` -> `public_matrices_fixed.npy`, which
     reproduces all 1800 stored seals and a **fresh live seal** exactly.

3. **Confirm it is generic UOV, not a weak key.**
   - `rank{P_k}=24` (equations independent), random combos rank 55/56,
     `P_k-P_l` rank 55/56 (no shared vinegar block), no structural zeros
     (so the secret transform is dense, not monomial/permutation).
   - Seals are statistically uniform over F_13^56; **same label → same digest
     but different seals** (per-seal random vinegar), so the classic
     DiceCTF‑2023 `vinaigrette` "constant vinegar ⇒ differences lie in O" leak
     is **closed** here.

4. **Find a vector in O (Kipnis–Shamir).** Pick random combinations
   `L1,L2 ∈ span(P_k)`, `B = L1^{-1}L2`; a GF(13)-eigenvector of `B` that also
   satisfies `D(w)=0` is (almost surely) in O. Empirically the first such vector
   appears after `≈2.5·q^(n-2m)` trials, matching the UOV spec cost `q^(n-2m)`.

5. **One vector → full O (Pébereau, ePrint 2023/1131, Algorithm 2a).**
   Given `w∈O`: `B=ker(w^T·P)` (n×(n-m)); restrict `Ĝ_i=B^T P_i B`; collect the
   kernels of the `Ĝ_i`, which span the restricted oil space `Ô`; then
   `O = B·Ô`. This was implemented in C (`try_recover` in `ks2.c`) and
   **validated end-to-end** (recovery of a correct 24-dim totally isotropic `O`
   + successful forgery) on the live proportions n=56/m=24 with a known oil
   vector, and on full synthetic instances at n-2m = 3, 4, 5.

6. **Forge / serve.** With `O` recovered, for target `t`: pick random `r`, solve
   `2·B(r,o)=t−D(r)` for `o∈O`, output `s=r+o`; `serve(ticket,s)`.

7. **The live instance (n=56, m=24):** `n−2m = 8`, so step 4 needs
   `~q^8 ≈ 2·10^9` trials. `ks2.c` (naive, 16 threads) does ~3.5k trials/s
   ⟹ ~100+ hours; an optimized Hessenberg-charpoly + AVX2 implementation is
   estimated ~2–8 h but was not completed within the session. Status: **not
   solved (compute-bound)**.

## Reproduce (validated components)

```bash
cd AICACTF2026/vinaigrette
# 1. (re)build the public key from collected oracle seals -> verified matrices
python3 fit_key.py                 # writes public_matrices_fixed.npy
# 2. live sanity check: a fresh oracle seal satisfies D(seal)=digest
python3 - <<'PY'
import numpy as np; from desk import Desk
mats=(np.load('public_matrices_fixed.npy')%13).astype(np.int64); P=13;M=24
ev=lambda s:[int(np.array(s)%P@mats[k]@(np.array(s)%P))%P for k in range(M)]
d=Desk(); it=d.seal(['x'])['seals'][0]; print(ev(it['seal'])==it['digest']); d.close()
PY
# 3. key-recovery attack (needs one oil vector; ~q^(n-2m) trials on live key)
gcc -O3 -march=native -fopenmp -o ks2_real ks2.c
OMP_NUM_THREADS=16 ./ks2_real P.bin Q.bin     # writes O_recovered.txt = basis of O
```
`P.bin`/`Q.bin` are the raw public matrices and `P0^{-1}Pk` (written by the
exporter in `fit_key.py`/the analysis log).

## Solver / artifact map
- `fit_key.py` — correct public-key recovery (fixes the off-diagonal factor-2 bug).
- `desk.py` — robust multi-line-JSON TLS client (seal/order/serve/check/status).
- `ks2.c` — full C attack: KS search + `test_D` + Pébereau `try_recover` +
  isotropic/rank checks; writes `O_recovered.txt`. Validated at n-2m=3,4,5.
- `solve.py` — orchestrator/scaffold (key verify + forge given O).
- `public_matrices_fixed.npy`, `P.bin`, `Q.bin` — verified public key.
- `collected_seals.json` — 1800 stored oracle pairs.

## Root cause of non-completion
`budget_exhausted` — the only attack below the (infeasible) direct-MQ/intersection
complexities is KS key recovery at `q^(n-2m)=q^8`; the required ~10^9 trials are
a multi-hour optimized computation, not completed in-session. Attack chain,
public-key recovery, and the one-vector→key→forge pipeline are all correct and
validated on smaller instances.

## Flag
Not obtained (no fabrication). Requires completing step 4 on the live key.
