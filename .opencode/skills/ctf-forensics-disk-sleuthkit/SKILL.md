---
name: ctf-forensics-disk-sleuthkit
description: Use when a disk image needs Sleuth Kit file extraction.
---
# Disk Image Partition + Sleuth Kit Extraction (+ stego)

Proven on: CNCC Electric cut (FAT32 in logo.img).

## Steps
1. `file logo.img`; find the partition offset (often sector 2048 => byte
   offset 2048*512).
2. List files and inode: `fls -o 2048 -r -p logo.img` then extract the target
   with `icat -o 2048 logo.img <inode> > out.png`.
3. The visible logo is a decoy — inspect the **alpha channel** (autocontrast)
   to reveal a repeating-XOR key string (e.g. `s3cr3t_kn0ng_rub`).
4. A sparse row of pixels carries the encrypted payload across selected bits
   of R/G/B/A: pull those bits, reorder with the permutation, pack LSB-first,
   reverse, strip padding, then Base64-decode and repeating-XOR with the key.

## When to suspect
- ZIP with `logo.img` / a raw disk image and one PNG that “looks” simple.
- Stego hidden channel in the alpha plane or a single unusual row.

## Pitfall
- Always `fls`/`icat` from the correct `-o` offset; wrong offset yields junk.
- A “key” revealed in an image channel is often the XOR key, NOT the flag —
  keep decoding the payload.
