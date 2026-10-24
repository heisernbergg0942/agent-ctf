# The Apparatus, Rapport

## Category
Cryptography

## Summary

The final tic-tac-toe board has X at C, E, G and O at F, I. X wins on its
third turn, so there are only 12 legal move histories to consider. The expected
`POCTF` prefix fixes the history to `C, I, G, F, E`, used as the repeated key
`CIGFE`. The ciphertext is a printable-ASCII Vigenere variant with `A=0` key
shifts.

## Steps

1. Enumerate legal alternating move sequences that produce the final board and
   end immediately on X's win.
2. Test them against the known flag prefix. `RWIYJ` subtracting `CIGFE` yields
   `POCTF`; this selects the sequence C → I → G → F → E.
3. Subtract the repeating `A=0` through `Z=25` shifts modulo printable ASCII
   (32 through 126) from both ciphertexts.

## Reproduce

```bash
python3 PointerOverflow2026/Crypto/TheApparatusRapport/solve.py
```

## Flag

POCTF{5.1486.QJ74B23NGPO5IM4V.O5KIYMHWDZXBPO65YX3PC2QEKM}

## Secondary message

`By salt and by ash, by the breath drawn but not returned, we open the way.`
