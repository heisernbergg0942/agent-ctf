# The War Story

## Category
Crypto / classical cipher

## Summary
The ciphertext uses only `A`, `D`, `F`, `G`, `V`, and `X`, identifying ADFGVX. The story's two code words are separate keys: `FIRE` keys the 6×6 substitution square, while `SOMME` keys the columnar transposition. The square fills with the unique letters of `FIRE`, followed by the unused characters in **digits-then-uppercase-letters** order (`0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ`). Decryption gives exactly `THEGERMANCRYPTOGRAPHY`.

## Steps
1. Fill the square below, with both rows and columns labelled `A D F G V X`:

   ```text
     A D F G V X
   A F I R E 0 1
   D 2 3 4 5 6 7
   F 8 9 A B C D
   G G H J K L M
   V N O P Q S T
   X U V W X Y Z
   ```

   (The first column in each row above is its ADFGVX row label.)

2. Undo the `SOMME` columnar transposition. Encryption writes the 42-coordinate string in rows of width five and reads columns in stable alphabetical key order: `E`, first `M`, second `M`, `O`, `S` (original column indices 4, 2, 3, 1, 0). Decryption restores:

   ```text
   VXGDAGGAAGAFGXFFVAFVAFXVVFVXVDGAAFFFVFGDXV
   ```

3. Decode coordinate pairs through the square. The result is exactly:

   ```text
   THEGERMANCRYPTOGRAPHY
   ```

4. `solve.py` also reapplies the transposition and asserts that it reproduces the supplied ciphertext. The decrypted text itself contains no wrapper, separators, or lowercase characters, so submission formatting is a separate normalization step.

## Reproduce
From the repository root:

```bash
python3 -m py_compile FinalRound/Crypto/TheWarStory/solve.py
python3 FinalRound/Crypto/TheWarStory/solve.py
```

Fresh output:

```text
[+] Exact plaintext: THEGERMANCRYPTOGRAPHY
[+] FLAG CANDIDATE (uppercase snake_case): NVR{THE_GERMAN_CRYPTOGRAPHY}
[!] Rejected by platform: NVR{THEGERMANCRYPTOGRAPHY}
[!] Rejected by platform: NVR{the_german_cryptography}
```

The ciphertext itself decrypts only to `THEGERMANCRYPTOGRAPHY`; the `NVR{...}` wrapper is event formatting, not decrypted content.

## Flag
Not solved — submission formatting is not yet platform-confirmed. The exact plaintext is documented above. Failure classification: `wrong_hypothesis`; the initial wrapper normalization was assumed rather than proven.
