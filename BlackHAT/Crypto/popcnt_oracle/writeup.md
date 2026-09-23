# Popcnt Oracle

## Category
Crypto (RSA oracle)

## Summary
The service (`prob.py`) picks fresh 1024-bit RSA primes, encrypts a random
`m` as `c = m^e mod n` (e = 65537), then answers unlimited queries
`x -> popcount(x^d mod n)`. Submitting `m` yields the flag. Since
`x = c·a^e mod n` decrypts to `a·m mod n`, the oracle gives
`popcount(a·m mod n)` for any multiplier `a` we choose.

## Attack
Let `y_i = 2^i·m mod n`, and query the doubling chain with multipliers
`+2^i` and `-2^i`:

- `w_i  = popcount(y_i)`
- `w'_i = popcount(n - y_i)`

Doubling gives an exact signal:

- **no wrap**: `y_{i+1} = 2·y_i`, so `w` stays *exactly* equal. A change in
  `w` therefore **proves a wrap** → bit 1 of the binary expansion of `m/n`.
- **wrap**: `n - y_{i+1} = 2(n - y_i)` exactly, so `w'` stays *exactly* equal.
  A change in `w'` therefore **proves no wrap** → bit 0.

Both channels stay equal only on a rare coincidence (~1.2% per step, ~25
positions out of 2100). Each such unknown bit is resolved exactly with a few
extra queries: for odd multipliers `a = 3, 5, 7, ...` the same two-channel
trick measures the first bit of `frac(a·y_i/n)`, i.e. which side of each
Farey-grid point `k/(2a)` the value `y_i/n` lies on. Intersecting those
intervals with the candidate intervals `[rest, rest+δ]` and
`[rest+1/2, rest+1/2+δ]` eliminates one of the two bit hypotheses (the
grid never straddles the points it shares with other grids, so a few
multipliers always suffice).

With all 2100+ bits known, `m = floor(n·B/2^K)` (checked ±1) is verified by
`pow(m, e, n) == c` and submitted on the same connection (keys are
per-connection).

## Reproduce
```bash
# local self-test
DYN_FLAG='BHFlagY{test}' python3 solve_remote.py --local
# remote (set HOST/PORT in solve_remote.py to the live instance)
python3 solve_remote.py
```

## Flag
BHFlagY{c993988a8f439982a9fb43f8eb2c9221}
