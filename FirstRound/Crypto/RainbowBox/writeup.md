# Rainbow Box

## Category
Crypto

## Summary
The PNG is not normal visual steganography in the final rendered RGB image.
The clue points at image planes: each RGB bitplane contains one noisy character.
Denoising the bitplanes reveals the flag characters in RGB channel/bit order.

## Steps
1. Download `rainbow_box.png`.
2. Split the image into RGB bitplanes.
3. Blur/autocontrast each bitplane to suppress random pixel noise and reveal the
   hidden glyph.
4. Read the non-noise planes in order:
   - `R0-R6`: `MetaCTF`
   - `G0-G6`: `{fly-bi`
   - `B0-B6`: `tpl4ne}`
   - `R7`, `G7`, and `B7` are filler/noise.

## Reproduce
```bash
python3 FirstRound/Crypto/RainbowBox/solve.py
```

Expected output:
```text
[+] FLAG: MetaCTF{fly-bitpl4ne}
```

The script also writes `bitplane_proof_sheet.png` showing the denoised bitplanes.

## Flag
MetaCTF{fly-bitpl4ne}
