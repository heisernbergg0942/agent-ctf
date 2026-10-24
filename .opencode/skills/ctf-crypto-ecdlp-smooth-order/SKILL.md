---
name: ctf-crypto-ecdlp-smooth-order
description: Use when ECC has a singular curve or a smooth group order.
---
# Singular / Smooth-Order ECC + Pohlig-Hellman DLP

Proven on: CNCC CurveCollapse (genus-2 curve), Clickclack.

## The collapse trick
A curve that collapses (singular genus-2 `y^2=f(x)` with `deg f=6`, or a form
`y^2=A x^3+1`) can be mapped onto **elliptic quotients** where the DLP lives in
a multiplicative group of smooth order `p+1`. Map the problem points (e.g.
Mumford divisors G, Q) to the quotients, solve the small DLPs, and recombine
with CRT.

## Recipe (Sage)
1. Parse the two curve points/divisors (`G`, `Q`).
2. Shift `x` by constant `c` so `f(x+c)` becomes `1 + A*x^6` (detect this
   special form).
3. Map G and Q to the two quotient elliptic curves.
4. `discrete_log` on each quotient (its order `p+1` is smooth -> PH is instant).
5. CRT-combine the two residues into the scalar k.

## When to suspect it
- deg-6/dbl-quadratic curve form, or a curve whose group order factors trivially.
- The intended scalar is small enough to reconstruct via CRT.

## Pitfall
- Factor the group order FIRST; only pursue PH when `p+1` is smooth.
- Singular curves map point addition to field multiplication — exploit the
  isomorphism instead of grinding the DLP.
