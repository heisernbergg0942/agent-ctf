# MISC02 — I NEED coffee (CSCV 2026 Jeopardy Finals)

## Category
Misc / Encoding (Unicode tag-character steganography + Caesar)

## Summary
The challenge description alone carries the flag. It is padded with invisible
Unicode **tag characters** (U+E0100–U+E017F). Subtracting `0xE0100` from each
tag char yields an intermediate ASCII string; adding `16` to every byte of that
string reveals the flag. The payload is repeated three times.

## Steps
1. Load the MISC02 description from `FinalRound/Jeo_cscv/challenges.json`.
2. Extract every character with codepoint in `0xE0100..0xE017F`.
3. Decode layer 1: `chr(ord(ch) - 0xE0100)`.
4. Decode layer 2: `chr(ord(ch) + 16)` (note: the encoded form of `'0'` is
   `0x20`/space, so a naive shift that skips spaces silently drops zeros —
   shift **all** bytes, including space).
5. Regex out `CSCV2026{...}`.

## Reproduce
```bash
cd FinalRound/Jeo_cscv/MISC02
python3 solve.py
# [+] FLAG: CSCV2026{w4k3_up_4nd_sm3ll_th3_c0ff33}
```

Standalone one-liner (from `FinalRound/Jeo_cscv`):
```bash
python3 - <<'PY'
import json
c=[x for x in json.load(open('challenges.json')) if x['name']=='MISC02'][0]
tags=[ch for ch in c['description'] if 0xE0100<=ord(ch)<=0xE017F]
print(''.join(chr(ord(ch)-0xE0100) for ch in tags)[:0] or
      ''.join(chr(ord(ch)+16) for ch in ''.join(chr(ord(x)-0xE0100) for x in tags)))
PY
```

## Flag
`CSCV2026{w4k3_up_4nd_sm3ll_th3_c0ff33}`
