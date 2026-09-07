# Apsara PhotoBomb

## Category

Crypto

## Summary

The encrypted raw RGB frames reuse CTR keystream material. XORing paired ciphertexts cancels the keystream and leaves a visual XOR of two plaintext frames. In the red-channel LSB of the footer, the flag is rendered as a 5x7 bitmap font.

## Steps

1. XOR `roll_01.enc` with `roll_03.enc`.
2. Interpret the result in the second frame dimensions, `480x640`.
3. Read the red-channel LSB footer for the first chunk.
4. XOR `roll_05.enc` with `roll_07.enc`.
5. Interpret the result in the second frame dimensions, `400x768`.
6. Read the red-channel LSB footer for the second chunk.

## Reproduce

```bash
python3 Crypto/AquaraPhotoBomb/solve.py
```

## Flag

```text
MPTC{n0nc3_r3u53_xor_b0th_ph0t0s_4nd_5ee_th3_4p54r4}
```
