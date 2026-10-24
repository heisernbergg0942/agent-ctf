---
name: ctf-stego-pixel-channels
description: Use when an image hides text in pixel RGB or bitplanes.
---
# Image Stego: Pixel RGB / Bitplane / Circle-Color

Proven on: CNCC Fatcat (circle RGB), RainbowBox (bitplanes), Takeum.

## Pattern A — flat-color circles / patches
Solid regions store ASCII in a color channel; sample one interior pixel per
region, read `(R,G,B)` as three ASCII codes = a char triple, concatenate in
visual order:
```python
from PIL import Image
im = Image.open('p.png'); px = im.load()
for (x,y) in circle_centers:      # flat centers
    flag += ''.join(chr(c) for c in px[x,y])   # e.g. (77,80,84)='MPT'
```

## Pattern B — RGB bitplanes
Split into R/G/B bitplanes; each holds one noisy glyph. Denoise (blur +
autocontrast) and read non-noise planes in order (R0..R6, G0..G6, B0..B6).
High bitplanes (7) are usually filler.

## Pitfall — decoys
`zsteg -a` may reveal a FAKE flag (e.g. green-channel `fak3_flag`) as a
distractor; the real flag is in the visually meaningful colors, not the LSBs.
Always confirm the structural/visual reading matches the flag wrapper.
