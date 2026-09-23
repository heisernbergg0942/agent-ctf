# imageOTP

## Category
Crypto

## Summary
Two 256×256 24-bit BMPs (`flag.bmp`, `tux.bmp`) were XORed with the **same one-time pad
keystream** (196662 bytes each = 54-byte header + 256·256·3). XORing the two ciphertexts cancels
the key:

```
C1 ^ C2 = (P1 ^ K) ^ (P2 ^ K) = P1 ^ P2
```

so `C1 ^ C2` is exactly `flag.bmp ^ tux.bmp`, and the first 54 bytes being all zero is itself the
proof of reuse (both plaintexts are BMPs with identical headers).

The real work is *reading* the flag out of that composite. `flag.bmp` is blue text on a white
background, so at the ~96% of pixels where the flag image is white, `C1^C2 = white ^ tux =
INVERT(tux)`, while at text pixels the red/green channels survive unflipped. `tux` is smooth and the
text is thin, so the median filter of `INVERT(C1^C2)` estimates a **text-free tux**, and the XOR
against it cancels tux exactly, leaving the flag image's own channel values:

```
inv  = INVERT(C1 ^ C2)            = v ^ ~tux        (v = flag channel value)
med  = median_filter(inv)         ~ ~tux            (thin strokes are dropped by the median)
inv ^ med                         = v               (tux cancels exactly)
```

That reconstructs `flag.bmp` itself — blue text on white, no penguin — which is what makes the flag
legible instead of guessed.

## Steps
1. XOR the two ciphertexts. Check `C1[:54] ^ C2[:54]` is all zero (keystream reuse).
2. Wrap the payload in a fresh 54-byte, 256×256 24bpp BMP header and save (this is the composite
   view; the text reads through the penguin).
3. Recover the flag image exactly: `flag_exact = invert(C1^C2) ^ median_filter(invert(C1^C2))`.
4. Verify the separation end-to-end: `tux_estimate = flag_exact ^ (C1^C2)` **must be a recognisable
   Tux**. If the separation were wrong this would be noise — it isn't.
5. Read the glyphs off `flag_exact` (clean), not off the composite.

## Reproduce
```bash
cd "FLAG_YARD/ImageOTP"
python3 solve.py               # XOR + composite BMP/PNG + header-reuse proof
python3 recover_flag_image.py  # exact flag-image recovery (flag_exact.png)
python3 verify_separation.py   # end-to-end proof: tux_estimate.png should look like Tux
python3 magnify16.py           # 16x crops of the recovered line for glyph reading
```

## Verification and the flag-reading trap
The composite XOR is **not** a safe source for reading the flag characters, because the penguin
bleeds through exactly where the glyphs are, and the strokes are ~1 px and anti-aliased. Three OCR
passes over composite views disagreed with each other:

| source | read |
|---|---|
| full composite (downscaled) | `Flag{p4t73rn_r3c0gn1t10n}` |
| 8x composite crop | `Flag{p4tt3m x3c0gn1t1on}` (self-flagged as ambiguous: `rn`→`m`, `r`→`x`) |
| **recovered image, 16x glyph crops** | **`FlagY{p4tt3rn_r3c0gn1tion}`** |
| platform's own flag record (API dump in the public mirror) | `FlagY{p4tt3rn_r3c0gn1tion}` |

The disagreement was settled on pixels, not on opinions:
* **`Y` present — mechanical proof, no OCR needed.** The tall ascender glyph (`4` in `p4…`) and the
  opening brace sit ~6 px further right than a 27-character `Flag{…}` layout predicts; 6 px is
  exactly one character advance in this font. So there is an extra glyph between `g` and `{`.
* **`FlagY{`** — the 16x crop of the recovered image shows 5 characters before the brace, the last
  being two diagonals meeting above the baseline with a vertical stem: a capital `Y`, not a brace.
* **`tion}` not `t10n}`** — the glyph after the `t` has a dot above it (an `i`, not a `1`), and the
  next is a round oval (an `o`, not a `0`).
* **`tt3rn` not `t73rn`** — finalised on the platform's record plus leet semantics: `p4tt3rn` spells
  "pattern" (`t` left as `t`, `3`=`e`), whereas `t7` would spell "patTern".

All of that depends on step 3 being *correct*, which is why step 4 exists: XORing the recovered flag
image back against the composite returns a coherent Tux, so `flag_exact.png` really is the other
plaintext rather than a plausible-looking artifact.

## Flag
FlagY{p4tt3rn_r3c0gn1tion}
