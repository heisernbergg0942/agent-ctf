# A Peculiar Game

## Category
Miscellaneous (POCTF 2026 — Wave 4, 137 pts, challenge id 86)

## Summary
`vienna-monthly-1486.pdf` presents an "1887 correspondence game" whose moves are
not a legal chess game — the first move, `1. Nxc3`, cannot occur from the initial
position, and a move pair is repeated. The anomaly is the point: every
destination square lies on **rank 3 or rank 4**, and the piece type is fixed by
the rank (rank 3 → knight capture `Nx…`, rank 4 → quiet pawn push). That is a
2×8 board of 16 symbols: one hexadecimal nibble per move.

The correct nibble mapping is **file-major**:

```
value = 2 * file_index(a=0 … h=7) + (rank - 3)
```

i.e. the file supplies the high three bits and the rank bit is the low bit.
Reading the 16 moves in the order played yields the team's 16-hex nonce.

## Steps
1. Extract the movetext from the PDF and ignore the PGN headers.
2. Move destinations in order:
   `c3 h3 e4 g4 h4 d3 h4 d3 a3 e3 d3 a3 g4 h3 h4 e4`.
3. Map each square with the file-major nibble formula:
   - `c3 → 4`, `h3 → 14 (e)`, `e4 → 9`, `g4 → 13 (d)`, `h4 → 15 (f)`,
     `d3 → 6`, `h4 → 15 (f)`, `d3 → 6`, `a3 → 0`, `e3 → 8`, `d3 → 6`,
     `a3 → 0`, `g4 → 13 (d)`, `h3 → 14 (e)`, `h4 → 15 (f)`, `e4 → 9`.
4. Concatenate: `4e9df6f60860def9`.
5. Wrap as the challenge marker (or submit the raw nonce; the platform accepts
   either).

## Reproduce
```bash
cd POCTF/Misc/4
python3 solve.py vienna-monthly-1486.pdf
```

Output:
```
[*] 16 moves: Nxc3 Nxh3 e4 g4 h4 Nxd3 h4 Nxd3 Nxa3 Nxe3 Nxd3 Nxa3 g4 Nxh3 h4 e4
[*] nibbles: [4, 14, 9, 13, 15, 6, 15, 6, 0, 8, 6, 0, 13, 14, 15, 9]
[+] NONCE: 4e9df6f60860def9
[+] FLAG: POCTF{4e9df6f60860def9}
```

## Verification
Live submission to `POST /challenges/peculiar-game/submit` returned:

```json
{"correct": true, "message": "The game concludes."}
```

The challenge page confirms: *“Once you have the 16-hex NONCE, paste it below
(or the full flag).”* The live per-team PDF is byte-identical to the stored copy
(MD5 `93ab0213d0bcf0997cd689c26c6acfa4`).

## Flag
`POCTF{4e9df6f60860def9}`

Note: an earlier rank-major reading (`value = 8*(rank-3) + file`) gives
`27cef3f30430e7fc` and is rejected by the platform. The file-major mapping above
is the one used by the generator.
