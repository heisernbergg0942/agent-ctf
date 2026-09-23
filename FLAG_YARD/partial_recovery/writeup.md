# partial_recovery

## Category
Crypto

## Summary
RSA-2048 with a 16-bit public exponent (`e = 0xa4ff = 42239`) and the low **512 bits of both** CRT
private exponents leaked (`dp mod 2^512`, `dq mod 2^512`). The leak sits exactly on the `n/4`
partial-key-exposure threshold, so the textbook construction is only marginally feasible and in
practice stalls: a one-shot univariate Howgrave-Graham lattice (beta = 1/2, epsilon = 0.0075) needs
m ~ 32, i.e. dimension ~66 with ~65k-bit entries, and had not finished after 25 minutes of LLL.

Three changes make it fast:

1. **Extract more known bits than the obvious construction.** From `k*p = e*dp + k - 1` reduced
   modulo **`e*2^512`** (not `2^512`) we get **528 known low bits of p**; the same for `dq` gives
   527 bits of q. That is 16 bits above the `n/4` threshold instead of 0.
2. **Center the unknown.** With `p = Pc + Mp*z` and `Mp = e*2^512` (not a power of two), take the
   interval for p from both primes being 1024-bit and `p*q = N`, then center z on the midpoint. The
   root bound becomes the *half*-width: `log2(X) = 494.06` instead of the full-width 2^497.6.
3. **Incremental ideal lattice at dimension exactly 2m.** For `f(z) = z + Pc*Mp^-1 mod N`, the level-m
   basis is `[N^m, N^(m-1)*f, ..., f^m, z*f^m, ..., z^(m-1)*f^m]`. If `Bprev` is a reduced basis at
   level m-1, an exact basis at level m is `[N^m] + [f*g for g in Bprev] + [z^(m-1)*f^m]`, so each
   degree reuses the previous reduction. `LLL(delta=0.75, eta=0.501)` (deliberately weak, hence fast)
   is enough for the short vector.

The root appears at **m = 15, dimension 30, in 161.5 s**. Candidates are verified by exact polynomial
GCD, and the factor is accepted only after `p*q == N`.

## Steps
1. Parse `output.txt`: `N` (2048-bit), `e = 0xa4ff`, `c`, `dp`, `dq`.
2. Recover `k = (e*dp - 1)/(p-1) = 36031` and `j = (e*dq - 1)/(q-1) = 3334` by brute force over
   `k < e` (`j` follows from `k*j*N = (e*dp + k - 1)*(e*dq + j - 1)`), then check the congruence
   `k*p == A + k (mod M)` with `M = e*2^512`, `A = e*dp - 1`.
3. Form the residue `P = (e*dp + k - 1) * k^-1 mod (e*2^512)` -> p known mod 528 bits; likewise
   `Q` mod `e*2^511` -> q known mod 527 bits. Cross-check `P*Q == N (mod M)`.
4. Center the unknown, build the incremental lattice, reduce degree by degree, recover the root.
5. `p = Pc + Mp*z`, `q = N/p`; check `p*q == N` and that `d mod (p-1)` / `d mod (q-1)` reproduce the
   leaked `dp` / `dq` mod 2^512.
6. `d = inverse(e, (p-1)*(q-1))`, `m = pow(c, d, N)`; check `pow(m, e, N) == c`.

## Reproduce
```bash
cd "FLAG_YARD/partial_recovery"

# stage 1: recover k, j and the residues (self-tested against a generated instance)
python3 solve_partial_step1.py

# stage 2: the lattice that actually lands (~161 s)
sage -c 'exec(open("solver/solve_incremental.sage").read())'

# independent verification of the returned factors
python3 solver/verify_result.py
```

## Verification
Run independently from the raw leaked data (not from the solver's own output):

| check | result |
|---|---|
| `p*q == N` | True |
| p, q both 1024-bit | True / True |
| Fermat primality on p, q | True |
| leaked `dp` == `d mod (p-1)` mod 2^512 | True |
| leaked `dq` == `d mod (q-1)` mod 2^512 | True |
| `k*p == e*dp + k - 1` exactly | True |
| `j*q == e*dq + j - 1` exactly | True |
| `pow(m, e, N) == c` | True |

The `dp`/`dq` checks are the decisive ones: they prove these are the primes that *generated the
leak*, not merely *a* factorization of N.

```
p = 158757034423205745848289333190700120860019430214822488691780318204059900305176609805078197281526581221021648298629658841949303238189202219117026563955435504202084030612444834888710857521747261244202403282116785170626499451531857470560936833912006807243235592196429031763915718623126273117588721201911843755999
q = 135135039758282267795645906874903310066052035056753330258092772074617748035890916045513141761325231008331030582386582100168466743661349399803719351704965336014799935482921716255380759498764263328405397505952833853999419997609981923626631506383967684017598749167042479154504439767748338939323185094606719901789
```

## Notes
* The shipped `server.py` takes the flag from `DYN_FLAG`, so a deployed instance's flag may differ
  from the one encrypted in the shipped `output.txt`; this writeup reports the shipped artifact.
* The plaintext bytes are literally `FLAGY{...}` — uppercase `FLAGY` in hex
  (`464c4147597b...`) — although the challenge states the format as `FlagY{}`. The decrypted value is
  reported as recovered rather than "corrected".
* Stage-2 lattice implementation: `solver/solve_incremental.sage` (written by Codex after I supplied
  the algebra and the dead ends; see `solver/METHOD.md`). My own equivalent one-shot Sage
  `small_roots` run (dimension ~68) was killed after 25 minutes without a result — the dimension,
  entry size, centering and incremental reuse are what made the difference.
* Pitfalls hit and fixed while getting here: `e*2^512` is **not** `2^528` (bit_length 528, but using
  a power of two as the modulus makes the residues look inconsistent); the un-centered bound
  `2^496` was *below* the true `2^497.6` and could silently exclude the real root;
  `jochemsz_may_integer` raises `IndexError` with `roots_method="resultants"`.

## Flag
FLAGY{Partial_key_exposure_Attack!!}
