# Columns of Holes

## Category
Miscellaneous — POCTF 2026, Wave 3 (challenge id 85, 127 pts) — punch-card
(Hollerith / IBM-029) steganography.

## Summary
The per-team memo (`memo.pdf`, batch ledger **#1486** = team id) encloses two
job tickets on page 2: two rendered 80-column IBM-029 punch cards, suffixes
**A** and **B**. The memo states the 16-character NONCE is *"distributed
through the payload region at the stride indicated by the PAT marker in the
card metadata"*, fragments to be combined *"in the usual alphabetical sequence
of the suffix (A, then B)"*.

Decoding the punches yields:

```
A: JOB#1486A   PID2008721/02/67OP:SDF21PAT#43  8JZIC83B2Z0SX4V99409QV62S8M1VKC45I3I
B: JOB#1486B   PID0906417/07/67OP:JIT90PAT#44  QRPR54CD80KD4IMDCHWIE8HC7D15EFXRDSPI
```

Columns 42–43 are blank, so the **payload region** is the 36-column field
`text[44:80]`.

The `PAT#xy` field is a two-digit instruction read as **(offset, stride)** — the
*first* digit is the 0-based start index inside the payload, the *second* is the
step. Each card contributes 8 characters (16/2):

| card | PAT | offset | stride | payload indices | fragment |
|---|---|---|---|---|---|
| A | `#43` | 4 | 3 | 4,7,10,13,16,19,22,25 | `CB049968` |
| B | `#44` | 4 | 4 | 4,8,12,16,20,24,28,32 | `584CE7ED` |

`CB049968` + `584CE7ED` → **`CB049968584CE7ED`**

Confirmed live: `POST /challenges/columns-of-holes/submit {"flag": "...nonce..."}`
→ `{"correct": true, "message": "Correct."}`, and `/api/challenges/85` then
reports `"solved": true`.

## Steps

1. **Get the memo.** `memo.pdf` is generated per team (it carries your team id
   as `BATCH LEDGER #1486`). Page 2 holds two 1600×640 RGB images.
   ```bash
   pdfimages -list memo.pdf      # two 1600x640 images on page 2
   pdfimages -png memo.pdf card  # -> card-000.png (A), card-001.png (B)
   ```
2. **Decode the punches.** The cards use the standard 12-row layout
   (`12, 11, 0..9`) with 80 columns. Row y-centres are
   `112,154,197,240,282,324,367,410,452,494,537,580`; column centres are
   `x = 60 + 19·c`. Sampling a 21×11 window per (row, column) gives a clean
   binary punch grid (holes are ~12×26 px, background 218, holes 10).
   Hollerith mapping: `A–I` = 12-1…12-9, `J–R` = 11-1…11-9,
   `S–Z` = 0-2…0-9, digits = single row.
3. **Locate the payload region.** The metadata block ends with `PAT#xy` at
   columns 36–41, columns 42–43 are blank, so the payload is columns 44–79
   (36 characters, exactly 80 − 44).
4. **Apply the PAT marker.** Read `PAT#43` as offset 4 / stride 3 and `PAT#44`
   as offset 4 / stride 4; take 8 characters from each payload:
   - A: `8JZIC83B2Z0SX4V99409QV62S8M1VKC45I3I` → indices 4,7,10,13,16,19,22,25
     → `CB049968`
   - B: `QRPR54CD80KD4IMDCHWIE8HC7D15EFXRDSPI` → indices 4,8,12,16,20,24,28,32
     → `584CE7ED`
5. **Combine A then B** → the nonce, and submit it.

### Why the obvious reading fails (recorded so the path is clear)
The intuitive reading "PAT#43 = stride 4, offset 3" produces
`IBS99214` + `584CE7ED` and is **rejected**. Every stride-4 read of the 36-char
payload (all 8×8 offset pairs), the concatenated (72-char) and interleaved card
payloads, reversed reads, and 2/3/4/5-stride sweeps were tested and rejected;
the accepted rule is the digit order **(offset, stride)** with a *different
stride on each card* (`3` for A, `4` for B), which is why A's fragment starts at
index 4 but steps by 3.

## Reproduce
```bash
cd POCTF/Misc/columns-of-holes
python3 solve.py                                   # uses card_A.png / card_B.png
python3 solve.py --memo memo.pdf                   # re-extracts both cards from the PDF
python3 solve.py --post "$POCTF_SESSION"           # submits and expects {"correct": true}
```
Output:
```
[*] card A PAT#43 -> offset 4, stride 3 -> CB049968
[*] card B PAT#44 -> offset 4, stride 4 -> 584CE7ED
[+] NONCE: CB049968584CE7ED
[*] submit -> {'correct': True, 'message': 'Correct.'}
```

## Flag
Platform-confirmed nonce (the raw nonce below is what the challenge endpoint
accepts; `/challenges/columns-of-holes/submit` returned
`{"correct": true, "message": "Correct."}` and `/api/challenges/85` then
reported `"solved": true`):

```
POCTF{CB049968584CE7ED}
```

Raw nonce: `CB049968584CE7ED`
