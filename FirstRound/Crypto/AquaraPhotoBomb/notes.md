# Apsara PhotoBomb Notes

## Confirmed

- The frames are raw RGB ciphertexts with identical byte length.
- XORing ciphertext pairs cancels reused CTR keystream for some pairs.
- Structured pairs:
  - `roll_01.enc ^ roll_03.enc`
  - `roll_02.enc ^ roll_06.enc`
  - `roll_05.enc ^ roll_07.enc`
- The clearest artifact is `roll_01 ^ roll_03` rendered as `640x480`.
- Its black footer has a structured low-bit signal in rows `453..464`.

## Current lead

`roll_01 ^ roll_03`, red-channel LSB, rows `453..464`, produces a 12x640 binary strip. It is not direct ASCII in simple row-major or column-major byte packing. The shape looks like a rendered/overlapped bitmap caused by XORing two frames with different dimensions (`640x480` and `480x640`).

Run:

```bash
python3 Crypto/AquaraPhotoBomb/solve.py
```

Then inspect:

```text
Crypto/AquaraPhotoBomb/analysis_out/xor_01_03_footer_lsb_rows_453_464.png
```

## Next ideas

- Model the footer as parity equations between the `640x480` coordinate system and the `480x640` coordinate system.
- Use crib text `MPTC{` against a rendered bitmap font if the final payload is visual text.
- Try extracting the black footer with a more accurate per-band keystream, not a global majority keystream.
