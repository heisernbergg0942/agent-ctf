# Roll Call

## Category
Crypto

## Summary
The server raises every roster hash to the same fresh exponent `k`.  A query can
therefore verify multiplicative relations between selected roster entries after
exponentiation.  Querying the product of all even IDs identifies any odd absent
member; if that fails, querying the product of all odd IDs identifies the even
absent member.

## Steps
1. Precompute `H(i)` for `0 <= i < 256`.
2. Send `c = product(H(i) for even i)`.  For each possible absent candidate,
   multiply the returned encrypted IDs at the positions where the even IDs would
   appear if that candidate were missing.  If the product equals `c^k`, that
   candidate is the absent odd ID.
3. If there is no match, the absent member was one of the even IDs.  Repeat the
   same test with the product of all odd IDs; this yields the exact even ID.
4. Submit the recovered absent ID for all 16 rounds.

## Reproduce
```bash
python3 "FLAG_YARD/Roll Call/challenge/solve.py"
```

## Flag
FlagY{9ed70233a7cb8d3365b51a939e1a508a}
