# Chimera Gate

## Category
Steganography / File-format polyglot

## Summary
The employee badge is a valid PNG with a complete ZIP archive appended after its IEND chunk. PNG decoders ignore data after IEND, while ZIP parsers locate their end-of-central-directory record from the end of the file. The appended archive contains `exfil_report.txt` with the containment token.

## Steps
1. Extract `badge_verification.png` from `chimera-gate.zip`.
2. Inspect the PNG structure: its IEND ends at offset `43619`, but the file is `190066` bytes long and the following bytes are the ZIP local-header magic `PK\x03\x04`.
3. Open the complete PNG as a ZIP archive and read its `exfil_report.txt` member.
4. Extract the `AJCCBC{...}` token from that report.

## Reproduce
```bash
cd Armstrongctf/Steganography/1
python3 solve.py
```

## Flag
AJCCBC{p0lygl0t_tr41l3r-331c8cea864a8b3fd46202c4b4137a15}
