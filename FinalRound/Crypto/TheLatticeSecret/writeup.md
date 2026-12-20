# THE LATTICE SECRET

## Category
Crypto — low-density subset sum / LLL

## Summary
The challenge provides 40 approximately 100-bit weights and a target equal to the sum of a secret binary subset. Its density is low enough for a Lagarias–Odlyzko lattice embedding and exact LLL reduction to recover the 40 subset bits. Reversing those bits, encoding the resulting integer as five big-endian bytes, hashing that value with SHA-256, and XORing the digest with the ciphertext recovers the flag.

## Steps
1. Parse `PUBLIC_WEIGHTS`, `TARGET`, and `ENCRYPTED_FLAG` from `secret/chall.py` without executing its file-writing generator code.
2. Build the 41-dimensional row lattice with rows `(2*e_i | weights[i])` for each weight and final row `(1, 1, ..., 1 | TARGET)`.
3. For a correct subset `x`, the combination `sum(x_i * row_i) - final_row` is `(2*x_0-1, ..., 2*x_39-1, 0)`. Every non-final coordinate therefore has absolute value 1, making this an unusually short vector.
4. Apply exact-arithmetic LLL and extract the reduced row matching that shape. Convert its coordinates with `x_i = (1 - row_i) / 2`.
5. Verify the recovered bits independently against the original target:
   ```text
   bits = 1100101010010011010010010010001001100110
   selected indices = [0, 1, 4, 6, 8, 11, 14, 15, 17, 20, 23, 26, 30, 33, 34, 37, 38]
   sum = 16657604446079629519682967403218
   ```
6. Reverse the bit string and parse it as a five-byte big-endian integer, yielding key material `664492c953`. Compute `SHA256(key_material)` and XOR the digest with the 31-byte ciphertext.
7. The resulting plaintext is the syntactically valid flag below. The supplied generator does not include its decryption routine, so the byte-order/hash construction is confirmed by the coherent plaintext and reproducible end-to-end decode rather than by source code alone.

## Reproduce
From the repository root:

```bash
python3 -m py_compile FinalRound/Crypto/TheLatticeSecret/solve.py
python3 FinalRound/Crypto/TheLatticeSecret/solve.py
```

A fresh run prints the verified target sum and:

```text
[+] Key material: 664492c953
[+] SHA-256 key: ca5e07c6a230b06b9e1d3288e9eb63ff4a77a9ab037e2dcb0cd2dc81c1f75885
[+] FLAG: NVR{LLL_finds_the_short_vector}
```

The solver uses only the Python standard library and accepts an optional path to another `chall.py`.

## Flag
NVR{LLL_finds_the_short_vector}
