# Excavation

## Category
Reverse Engineering (POCTF 2026 — Wave 1, REV-122) — game save format reversing

## Summary
Four saves of the fictional RPG *Sepulchure of the Undying*. All share a 12-byte
plaintext header; the payload is **XOR-encrypted with an 8-byte repeating key
that differs per save file**. The key falls to per-residue English-frequency
scoring (8 × 256 candidates per file). Decrypted, the payload is a simple
serialized save: player name, stats, item count, then `0x10`-prefixed item
records. The token is the **acrostic of the base item names in stored index
order** — the team save has exactly 16 items.

Chain: **header parse → repeated-ciphertext analysis → key length 8 → per-file
XOR key → save-format parse → item-name acrostic**.

## Steps
1. Header is identical in all four files:
   `9e e1 c7 21 | 02 00 02 00 | <u32le total_length>`; `total_length` equals
   the file size, payload starts at offset 12.
2. Byte statistics: no ASCII, ~157–195 distinct byte values, IOC ≈ 0.008–0.010
   (vs 0.0039 random) — lightweight obfuscation, not real encryption.
3. Repeated-ciphertext search: sample2 has a 46-byte repeat at 445 and 493
   (distance 48), sample3 at 602/650 (48), plus 24/56/304 gaps; gcd of all
   repeat distances = **8** ⇒ repeating-key length divides 8.
4. Position-dependent keystreams are ruled out by the 46-byte identical
   repeats; ECB is ruled out because the repeats do not align to 16-byte
   blocks. Model: `C[i] = P[i] ^ K[i mod 8]`, key per file.
5. Recover each key by scoring all 256 candidates per residue under an English
   frequency model (space highest, letters by frequency, controls near zero).
   Keys recovered:
   ```
   sample1  9fd3468039032887
   sample2  aec2ad61a3ffac3b
   sample3  c60923c8fcd79018
   team     45ce38db12ca7c57
   ```
6. Parse the decrypted payload:
   ```
   u8 0x01, u32le, u8 name_len, name, ~10 bytes stats, u16le item_count,
   item*: u8 0x10, u8 index, u8 f1, u8 f2, u8 name_len, name(UTF-8),
          u8 suffix, u8 0x00, description(UTF-8)
   ```
7. Take the first character of each base name, ordered by stored `index`:
   - sample1 (5 items) → `TORCH`
   - sample2 (10 items) → `SILVERMOON`
   - sample3 (13 items) → `NIGHTENDSSOON` ("night ends soon")
   - team (16 items) → the token.

## Reproduce
```bash
cd POCTF/Rev/3
python3 solve.py sample1.sav sample2.sav sample3.sav   # TORCH / SILVERMOON / NIGHTENDSSOON
python3 solve.py team_1486.sav
```
Artifact SHA-256s:
`sample1 6ed4defc…9ac1a2`, `sample2 d2660f5a…c8582c`,
`sample3 1bd14187…78e1b0`, `team_1486 e4b21aa1…bb680e`

## Flag
`2R46QQ25GG2FC5XR` (submit raw, or `POCTF{2R46QQ25GG2FC5XR}`)

**Platform: accepted (confirmed by operator).**

## Item acrostic (team_1486)
| idx | base name | letter |
|---:|---|---|
| 0 | 2-star runic band | 2 |
| 1 | Rusted spirit-medallion | R |
| 2 | 4-quadrant ephemeris | 4 |
| 3 | 6-ward amulet | 6 |
| 4 | Quartering blade | Q |
| 5 | Quartering blade | Q |
| 6 | 2-star runic band | 2 |
| 7 | 5-knot cord | 5 |
| 8 | Ghost-key | G |
| 9 | Ghost-key | G |
| 10 | 2-star runic band | 2 |
| 11 | Foxglove satchel | F |
| 12 | Cracked séance disc | C |
| 13 | 5-knot cord | 5 |
| 14 | Xylophone plate | X |
| 15 | Rusted spirit-medallion | R |

## Gotchas / notes
- **UTF-8 item name**: `Cracked séance disc` stores `é` as `c3 a9`; a naive
  printable-ASCII name check rejects the `0xa9` continuation byte and silently
  drops the record (that cost the fifth letter on the first pass). Validate the
  name by attempting a UTF-8 decode, not per-byte ranges.
- The suffix byte is separate from the name (e.g. `%`, `$`, `!`, space), which
  explains odd-looking concatenations if you dump fields as a flat string.
- Public writeup (`Kinsoro/pointeroverflowctf-Writeups-2026`) was used for the
  *mechanism* only; everything above was reproduced on this team's own
  artifacts (sample keys matched theirs bit-for-bit, confirming the model).
- The token is per-team: it comes from `team_1486.sav`, not from anyone
  else's save.
