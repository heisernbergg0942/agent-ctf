# Quadratic CRT

## Category
Crypto

## Summary
The flag (as a 64-byte integer) is embedded as `x = int(flag) * a` in the
quadratic field `K = Q(sqrt(-7))`, using ring-of-integers arithmetic in
`O = maximal_order(K)` (which has Z-basis `{1, (1+a)/2}` since `-7 ≡ 1 mod 4`).
Two random moduli `m1, m2 ∈ O` are chosen and the challenge leaks
`y1 = x mod m1` and `y2 = x mod m2`.

This is just CRT over the Euclidean domain O (the ring of integers of
Q(sqrt(-7)) is a PID/Euclidean domain), analogous to classic integer CRT.
Since `m1` and `m2` are coprime (gcd is a unit), we can:

1. Implement Euclidean division in `O` by rounding the quotient in `K` to the
   nearest element of `O` w.r.t. the basis `{1, om}` where `om = (1+a)/2`.
2. Run the extended Euclidean algorithm over `O` to get Bezout coefficients
   `u, v` with `u*m1 + v*m2 = g` (a unit).
3. Reconstruct `x mod (m1*m2)` via the standard CRT combination formula,
   scaled by `g.inverse_of_unit()`.
4. The reconstructed `x0 mod M` differs from the true `x = flag*a` (which has
   zero "rational" part in the `{1,a}` basis) by some multiple `t*M` for
   `t ∈ O`. We solve the resulting linear Diophantine condition (forcing the
   `1`-coefficient of `x0 + t*M` to vanish) directly for `t`, recovering the
   exact `x`, hence `flag = x/a`.

The first candidate (`k=0`) already gave a printable 64-byte flag.

## Steps
1. Loaded `chal.sage`/`output.txt`, identified `K.<a> = QuadraticField(-7)`,
   `O = K.maximal_order()`.
2. Wrote `round_elt`/`divmod_O`/`xgcd_O` for Euclidean division & extended GCD
   in `O` using basis `{1, (1+a)/2}`.
3. Computed Bezout identity for `m1, m2`, combined `y1, y2` via CRT to get
   `x0 mod (m1*m2)`.
4. Solved the linear congruence to find the exact integer multiple of
   `M = m1*m2` needed to zero out the rational part, recovering `x = flag*a`.
5. Divided by `a`, converted to bytes → flag.

## Reproduce
```bash
sage "Quadratic CRT/solve.sage"
```

## Flag
FlagY{qu4dr4t1c_1nt3g3rs_ar3_fun_abc360fd85fae6c0b1adf0d678ac41}
