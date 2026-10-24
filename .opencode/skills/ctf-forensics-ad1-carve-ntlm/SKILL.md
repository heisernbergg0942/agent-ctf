---
name: ctf-forensics-ad1-carve-ntlm
description: Use when evidence is an AD1 image needing SAM/NTLM carving.
---
# AccessData AD1 Logical Evidence: Carve + NTLM

Proven on: CNCC ClickFix, SivGech, TakeumFinancialTicket.

## When
Evidence is a `.ad1` AccessData logical image (often inside an AES-encrypted
zip whose password is given). No public parser is needed — treat it as a raw
blob to carve.

## Carve files from the raw blob
```python
import zlib
for m in re.finditer(rb'...)', blob):   # match common file magic in the blob
    write chunk
# OR simpler: strings/blob grep for SAM, SYSTEM, flag.jpg, .lnk names
```
LNK artifacts (`flag.lnk` -> `C:\Users\<user>\Downloads\flag.jpg`) reveal the
user profile and file of interest.

## Password recovery via SAM/SYSTEM
1. Carve out `SAM` and `SYSTEM` hives, dump the local account NTLM hash
   (`secretsdump.py -sam SAM -system SYSTEM LOCAL`).
2. Crack with hashcat mode 1000 + a targeted wordlist and mangling rules
   (`T0XlCv2.rule`), or reconstruct the password from clues (pet names/photo
   filenames, screenshots describing the victim's scheme).
3. Use the recovered password to decrypt a nested encrypted archive.

## Pitfall
- Read the outer zip password from the challenge description; AES zips need
  `7z x -p'...' -oout/`.
- The AD1 may span huge sizes; grep for magic/`MZ`/`PK`/`Rar!` headers rather
  than parsing the container.
