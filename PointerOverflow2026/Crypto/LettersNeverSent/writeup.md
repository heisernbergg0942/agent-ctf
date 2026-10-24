# Letters Never Sent

## Category
Cryptography

## Summary

The recipient is Admiral Sir Francis Beaufort and the letter explicitly calls his
method a “reciprocal tableau.” This identifies the Beaufort cipher. Using the
known required flag prefix `POCTF` against the ciphertext prefix `XGPTP` yields
the repeated key `MURMUR`, which is the key concealed by the letter artwork.

## Steps

1. Recognize `Francis Beaufort` and “reciprocal tableau” as the Beaufort cipher
   clue.
2. Use the known plaintext/ciphertext prefix to derive the key:
   `key = ciphertext + plaintext (mod 26)` gives `MURMU`; the repeated key is
   `MURMUR`.
3. Decrypt alphabetic characters with `plaintext = key - ciphertext (mod 26)`;
   keep punctuation and digits unchanged.

## Reproduce

```bash
python3 PointerOverflow2026/Crypto/LettersNeverSent/solve.py
```

## Flag

POCTF{2.1486.Q6RXKIBL6ZYCKCCP.UPDPLOSF74YZEO2LFY7TJLCKXI}
