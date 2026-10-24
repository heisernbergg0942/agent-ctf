# Machine Room: Seal Authority

## Category
Crypto

## Summary
The authority seals records with a secret-prefix SHA-256 MAC,
`SHA256(secret || record)`. SHA-256 length extension lets us append another
field without knowing the secret. The board parses duplicate fields from left
to right and retains the last value, so appending `|scope=release` overrides
the authority's signed `scope=review` field.

## Steps
1. Request a normal record from `/api/seal`; the authority returns the record
   bytes and its 32-byte SHA-256 seal.
2. Treat the seal as the SHA-256 internal state after hashing the unknown
   secret and issued record.
3. For candidate secret lengths, append the appropriate SHA-256 glue padding,
   then continue hashing `|scope=release` from the recovered state.
4. Submit each forged record and seal to `/api/submit`.
5. A secret length of 41 bytes verifies. The board sees the appended duplicate
   field last, honors release scope, and returns the clearance.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Crypto/SealAuthority/solve.py
```

## Flag
`flag{s34l_3xt3nd3d_pr0_3485a147e9}`
