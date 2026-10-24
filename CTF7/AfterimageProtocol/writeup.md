# Afterimage Protocol

## Category

Forensics / Steganography

## Summary

The metadata flag and the green-LSB `Archive Preview` are planted decoys. The
real data is in PNG scanline filter bytes, which are destroyed by normal image
re-saving. Those bytes decode an AP/3 instruction record. AP/3 specifies a
Morton-ordered RGB-LSB extraction, followed by a keyed PCG-shuffled green-bit
pool. The resulting AP3 frame carries encrypted compressed text and an
authenticated BLAKE2s tag.

## Steps

1. Preserve the original PNG and inflate its concatenated IDAT stream.
2. Read each scanline's PNG filter byte. Map filter values `1..4` to base-4
   digits and pack four digits per byte. The decoded stage contains an `AP/3`
   instruction record.
3. Normalize the image as specified (`R&FE`, `G&FD`, `B&FE`) and SHA-256 its
   RGB byte rows.
4. Apply the AP/3 Morton extraction and PCG/Fisher-Yates pool permutation.
5. Verify the AP3 frame tag, derive the BLAKE2s keystream, decrypt, and inflate
   the final text.

## Reproduce

```bash
python3 CTF7/AfterimageProtocol/solve.py \
  CTF7/AfterimageProtocol/afterimage.original.png
```

## Flag

CREST{f1lt3rs_b3f0r3_p1x3ls_9f42d8e1}
