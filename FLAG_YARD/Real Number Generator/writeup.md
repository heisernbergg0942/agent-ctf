# Real Number Generator

## Category
Crypto

## Summary
A seeded stream cipher whose "RNG" is a Decimal recurrence over `e` and `pi`:
`state = e·state mod pi`, output byte = IEEE-754 double of `sqrt(|sin(state)+cos(state)|)`.
The 48-bit seed is fixed and 13 known keystream bytes (from the fixed plaintext
header `The flag is: `) leak the first output exactly. Because `math.e` and
`math.pi` are double-precision, the recurrence is exactly a **dyadic-rational
linear congruence**: `state₁ = (E·seed mod P)/2⁵¹` with `E = int(math.e·2⁵¹)`,
`P = int(math.pi·2⁵¹)`, so recovering the seed reduces to one modular inverse
over a small window. The flag body is additionally protected by
`shake_256(str(seed))` — once the seed is recovered, un-shake and XOR.

## Steps
1. `ks[i] = enc[i] XOR b'The flag is: '[i]` for `i < 13` → first double
   `r1 = unpack('<d', ks[:8]) = 1.1708084147999367` and 5 bytes of `r2`.
2. From `r1`: `|sin(s)+cos(s)| = r1²` up to sign; solve `sin(s)+cos(s) = ±r1²`
   for `s ∈ [0, π)` (two arcsin branches per sign → up to 4 candidates).
3. Exact identity: with `E = int(math.e * 2**51)` and `P = int(math.pi * 2**51)`,
   `e_double = E/2⁵¹`, `pi_double = P/2⁵¹`, so
   `s = (E·seed mod P)/2⁵¹` ⇒ `m = E·seed mod P = round(s·2⁵¹)` (integer).
4. For each `s` candidate, window `m ± 1500` (float-noise margin, measured worst
   case ≈125): `seed = (m/g)·(E/g)⁻¹ mod (P/g)` with `g = gcd(E,P)=1`, keep
   `seed < 2⁴⁸`, verify by re-running the exact Decimal simulation (all 13 bytes
   must match). Unique seed recovered: `22933217634325`.
5. Decrypt: `msg = enc XOR keystream(50 bytes)`; flag = `msg[13:] XOR
   shake_256(str(seed).encode()).digest(37)`.

## Reproduce
```bash
cd "FLAG_YARD/Real Number Generator" && python3 solve.py
```
(solve.py re-derives the keystream from seed `22933217634325` and prints the flag;
recovery path in `test_attack.py`.)

## Flag
`FlagY{r34lly_n0t_g00d_RNG_9aedfc5b67}`