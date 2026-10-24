# Handshake-v2

## Category
Crypto

## Summary

The service implements a toy LWE key exchange. It publishes `M`, `b = M·s + 2e`
with a small secret `s ∈ [-64, 63]` and small error `e`, then seals the flag with
`AES-GCM(SHA256(",".join(s)))`. The intended hardness is LWE.

The break is a missing public-key validation. The server accepts an **arbitrary**
64×64 matrix `pA` and returns the reconciliation hint

```text
sig[i] = signal(<pA[i], s> mod Q)
signal(x) = 0 if centered(x) in [-Q/4, Q/4] else 1
```

A real client would send `pA = R·M + 2E`, but nothing checks that. We can
therefore ask chosen linear queries about `s` directly.

`signal` is symmetric (`signal(x) == signal(-x)` except for two values out of
`Q`), so `pA = t·I` recovers only `|s[i]|`. A second phase sends rows
`t·(e_r + e_i)`, giving `|s[r] + s[i]|`, which distinguishes equal from opposite
signs. One global sign remains and is fixed by checking which of `s` / `-s`
satisfies `b = M·s + 2e` (difference even and `|·| ≤ 128`).

## Steps

1. Solve the 4-nibble SHA-256 proof of work.
2. Capture `N`, `Q`, `M`, `b`, and the sealed flag (`nonce || AES-GCM ct`).
3. **Phase 1 — magnitudes.** For ~30 random `t`, send `pA = t·I`. For each
   coordinate, keep `v ∈ [-64, 63]` whose bit vector
   `(signal(t·v))_t` matches; this yields `{m, -m}`, so `|s[i]| = m`.
4. **Phase 2 — relative signs.** Pick `r` with the largest magnitude. For ~30
   random `t`, send rows `t·(e_r + e_i)` (row `r` is `t·e_r`). For each `i`,
   recover `w = |s[r] + s[i]|`. Then:
   * `w == |s[r]| + |s[i]|` → same sign,
   * `w == ||s[r]| - |s[i]||` → opposite sign.
5. **Global sign.** Test `s` and `-s` against `b`: the correct one gives
   `b - M·s ≡ 2e (mod Q)` with every entry even and `|centered| ≤ 128`.
6. Derive `key = SHA256(",".join(str(x) for x in s))` and decrypt the sealed
   blob with AES-GCM (12-byte nonce, no AAD).

The `capture.json` written by the solver contains `M`, `b` and the sealed flag,
so the offline part can be retried without a new connection (the secret is
per-connection; the analysis is instant).

## Reproduce

```bash
cd FLAG_YARD/Handshake-v2
python3 solve.py tcp.flagyard.com 15926
```

Output:

```text
== Handshake v2 : LWE key exchange ==
[*] pow: sha256(8df8124d + X).hexdigest() must start with 0000
[*] captured M, b, sealed flag (67 B), sessions=96
[*] magnitudes recovered (|s| max = 63)
[*] relative signs recovered
[*] b-check passed; secret confirmed
[+] FLAG: FlagY{24db0e96102e44a70b790c9dc1102a1}
```

## Why the first attempt needed a second phase

A naive `pA = t·I` solver stalls: for every nonzero coordinate the candidate set
is exactly `{m, -m}`, because `signal` cannot distinguish `x` from `-x` except
at the single boundary value `±(Q//4 + 1)`. Phase 2 breaks that symmetry
without any lattice reduction.

## Flag

```text
FlagY{24db0e96102e44a70b790c9dc1102a1}
```
