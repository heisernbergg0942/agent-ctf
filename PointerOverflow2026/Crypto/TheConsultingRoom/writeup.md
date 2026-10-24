# The Consulting Room

## Category
Cryptography

## Summary

The compliance endpoint is a CBC padding oracle. It returns a distinct JSON
field for valid versus invalid PKCS#7 padding, despite returning HTTP 400 for
the latter. By placing each ciphertext block under test in the final position
of a correctly sized five-block request and manipulating its predecessor, the
plaintext can be recovered one byte at a time.

## Steps

1. Confirm that the original record produces `{"padding":"valid"}`.
2. Preserve the required 80-byte record length while moving each two-block
   test pair to the record tail; this makes the target the padded final block.
3. Modify a byte of its predecessor to force a candidate PKCS#7 padding value.
   The `valid`/`invalid` result reveals each intermediate CBC byte.
4. XOR the recovered intermediate bytes with the original preceding block and
   remove PKCS#7 padding.

## Reproduce

```bash
POCTF_TOKEN='<team token>' python3 PointerOverflow2026/Crypto/TheConsultingRoom/solve.py
```

The solver rate-limits itself below 1,000 requests/minute and does not store
the API token.

## Flag

POCTF{72.1486.MYOBVYYW7P3BBI37.3K4ZQS4BM4EZQGKODSONDPQHQB}
