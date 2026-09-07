# Beyond The Boundary

## Category
Crypto

## Summary
The artifact describes vector spaces over GF(2). `boundary_2` spans the true boundary subspace, while `boundary_1` is a list of parity checks for the combined boundary and message subspace. Taking the nullspace of `boundary_1` gives the 69-dimensional combined space. Modding out the 62-dimensional boundary span leaves a 7-dimensional quotient, which is exactly one scrambled ASCII character per ciphertext entry.

## Steps
1. Parse each hex vector as a 96-bit GF(2) row.
2. Row-reduce `boundary_2` to get the boundary rank, 62.
3. Compute the nullspace of `boundary_1`; it has dimension 69.
4. Extend the boundary basis with seven vectors from that nullspace to build a quotient basis.
5. Reduce every ciphertext vector modulo the boundary basis to obtain one 7-bit quotient coordinate.
6. Use the known `SkillBit{...}` flag wrapper to recover the invertible 7-bit linear map.
7. Apply the map to every ciphertext coordinate.

## Reproduce
```bash
python3 FinalRound/Crypto/BeyondTheBoundary/solve.py
```

## Flag
SkillBit{th3_b0und4ry_c4nn0t_h1d3_1ts_h0l3s}
