# Panoptican

## Category
Reverse Engineering (POCTF 2026 — Wave 3, REV-300)

## Summary
A stripped Linux x86-64 PIE (14.5 KB) that pretends to be a biometric verifier.
`main` parses a P5 PGM, hard-requires 32×32 / maxval 255, then computes the
sum of squared differences against an embedded 32×32 reference and prints
`MATCH` if the SSD is ≤ 0x7d0. On match it prints
`AUTH: <key[i] ^ ref[i]>` for 128 bytes.

**The authorization code does not depend on the submitted photograph at all.**
The 128-byte key at `.rodata+0x70` and the 1024-byte reference at
`.rodata+0xf0` are both in the file, so one XOR recovers the code statically.
The "enrolled face" is a synthetic 32×32 avatar, not a photograph.

## Steps
1. `file` → stripped PIE, dynamically linked, 14,544 bytes. `strings` shows
   `usage: %s <image.pgm>`, `P5`, ` %d %d %d`, `MATCH`, `AUTH: %s`,
   `REJECTED`, plus a dense run of `<` characters (the reference image).
2. Run it: `./panoptican x.jpg` → `image load failed (rc=-1)`; usage requires
   a `.pgm`.
3. Disassemble `.text` (only 0x3c9 bytes). The whole verifier is `main`:
   - `fscanf(f, "%2s", magic)`; `strcmp(magic, "P5")`
   - `fscanf(f, " %d %d %d", &w, &h, &max)`; require `w==32`, `h==32`,
     `max==255` (cmp 0x20 / 0x20 / 0xff)
   - one whitespace `fgetc`, then `fread(buf, 1, 0x400, f)` — must read exactly
     1024 bytes
   - compare loop over `ref = 0x20f0`, `input = stack buf`:
     `sum += (input[i] - ref[i])^2`; `cmp sum, 0x7d0; ja REJECTED`
   - on match: `r8 = 0x2070` (key), `rdi = 0x20f0` (ref);
     `out[i] = key[i] ^ ref[i]` for `i < 0x80`, null-terminate at 0x80,
     `printf("AUTH: %s")`
4. Both blobs live in `.rodata` (vaddr == file offset, 0x2000), so the code is
   `file[0x2070:0x20f0] XOR file[0x20f0:0x20f0+128]`.
5. Verification: write the 1024-byte reference out as `P5\n32 32\n255\n` + raw
   pixels and feed it to the **actual binary** → `MATCH` and the same
   `AUTH:` line, exit 0.

## Reproduce
```bash
cd POCTF/Rev/1
python3 solve.py extracted/panoptican
```
Dynamic confirmation with the real binary:
```bash
python3 - <<'PY'
d=open('extracted/panoptican','rb').read()
open('/tmp/match.pgm','wb').write(b'P5\n32 32\n255\n'+d[0x20f0:0x24f0])
PY
./extracted/panoptican /tmp/match.pgm
```
Binary SHA-256: `36ad6b6c1a19738b71709550d10aa661970a4d624feb4b3ac02016695d0dab1d`

## Flag
`POCTF{120.1486.1bf6b24382a002da.46EJQM66OT6ORFDXRGO7JJYZBN}`

## The enrolled reference ("whose face?")
The reference at `0x20f0` is a **synthetic 32×32 avatar**, not a photograph —
only 9 gray levels exist in the whole image:

| value | role | pixels |
|---|---|---|
| 170 | light disc (face fill) | 623 |
| 60 | mid background | 369 |
| 30 | two 3×3 eyes at x=6–8 / 19–21, y=9–11 | 18 |
| 40 | straight 8-px mouth at y=22, x=8–15 | 8 |
| 142–160 | anti-aliased disc edge | 6 |

So no subject identity can be recovered from the image itself: Panoptican
"pre-enrolled" a stock face glyph, and the shipped verifier authenticates
anyone whose 32×32 image lands within SSD ≤ 2000 (≈ 2 grey-levels² average) of
it. The code's structure — `120` (challenge) · `1486` (team) ·
`1bf6b24382a002da` (8-byte digest) · 27-char base32 tail — carries no identity
either. Recorded for the case file: the "biometric" enrolment is a placeholder,
consistent with a bankrupt vendor's sealed binaries being decorative.
