# SQ_NOTICE10 — The Palette That Did Not Change

## Category
Forensics / Steganography (palette metadata)

## Summary
The archive holds two revisions of Notice 10 artwork (`NOTICE10.PCX` current,
`NOTICE10.BAK` retained prior copy) plus a utility doc (`PALSWAP.DOC`) and the
notice text (`NOTICE10.TXT`). Both images carry the same pixel data, but their
16-colour palettes are stored in different **orders**. `PALSWAP` files palette
entries in **edit order** (most recently edited first), and `PALSWAP.DOC` states
the edit-order table can only be recovered from **both** revisions.

`NOTICE10.BAK` is in the standard EGA numeric order; `NOTICE10.PCX` is the same
16 RGB values permuted. Mapping each PCX entry back to its BAK (numeric) index
yields a 16-entry permutation stating, for output position *k*, the **station
number** of that palette entry. Per `NOTICE10.TXT`, each station number is read
as a **column** of the notice paragraph: paragraph row *k*, character at column
`station`. That produces a 16-character designation, validated by the seal check
CRC-32 in `PALSWAP.DOC`.

The designation then unseals a 28-byte clearance block via repeating-key XOR.
A `FLAG{...}` string in the PCX header is an intentional decoy — paragraph 14
orders: *"discard any value recovered from the image data itself."*

## Steps
1. Download `NOTICE10.ZIP`; confirm SHA-256 against `SHA256SUMS.txt`.
2. Extract the EGA palettes (header bytes 16..63) from `NOTICE10.PCX` and
   `NOTICE10.BAK`.
3. Build the station table: `edit_order[pos] = index_of(PCX_color[pos]) in BAK`.
   Result: `[15,5,7,14,10,0,1,3,11,13,6,12,2,4,9,8]`.
4. Parse the 16 paragraph tokens (chars 0–15 of each line body) from
   `NOTICE10.TXT`.
5. Designation: `d[k] = row[k][edit_order[k]]` → `IRONLETTER535060`.
6. Verify `CRC-32("IRONLETTER535060") == 0x4F8A6DDF` (seal check).
7. Unseal the block: `clearance = BLOCK XOR (designation repeated)`.
8. Verify `CRC-32(clearance) == 0x59924A23` (block check).

The decoy `FLAG{PALETTE_INDEX_SWAP_OK}` lives in the PCX header filler and is
discarded per paragraph 14.

## Reproduce
```bash
python3 GovWare2026/SQ_NOTICE10/solve.py
# or against a locally saved archive:
python3 GovWare2026/SQ_NOTICE10/solve.py NOTICE10.ZIP
```

Expected output:
```
[*] palette edit order (pos -> station): [15, 5, 7, 14, 10, 0, 1, 3, 11, 13, 6, 12, 2, 4, 9, 8]
[*] designation = IRONLETTER535060  (CRC-32 4F8A6DDF)
[+] FLAG: flag{n0t1c3_t3n_807d408b05}
```

## Flag
`flag{n0t1c3_t3n_807d408b05}`
