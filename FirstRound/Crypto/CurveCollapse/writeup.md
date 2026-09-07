# Curve Collapse

## Category

Crypto

## Summary

The given genus-2 curve is `y^2 = f(x)` with `deg(f) = 6`. After shifting `x` by a constant `c`, the polynomial becomes:

```text
f(x + c) = 1 + A*x^6
```

That special form collapses the Jacobian through two elliptic quotients:

```text
E1: Y^2 = A*X^3 + 1
E2: Y^2 = X^3 + A
```

The order `p + 1` is smooth, so the discrete logs on both quotient curves are recovered with Pohlig-Hellman and combined with CRT.

## Technique

1. Parse the Mumford divisors `G` and `Q`.
2. Shift the curve by `c`.
3. Map `G` and `Q` to the two elliptic quotients.
4. Solve both elliptic-curve DLPs with Pohlig-Hellman.
5. Combine the two residues with CRT.
6. Try the CRT representatives below `p`; the second one decrypts the XOR stream made from `SHA256(str(secret))`.

## Reproduce

```bash
python3 Crypto/CurveCollapse/solve.py
```

Output:

```text
[+] FLAG: MPTC{my_fri3nd_15_n0t_4_g3n1u5}
```

## Flag

```text
MPTC{my_fri3nd_15_n0t_4_g3n1u5}
```
