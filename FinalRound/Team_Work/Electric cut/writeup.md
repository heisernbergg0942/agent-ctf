# Electric cut

## Category
Forensics

## Summary
The provided ZIP contains a 64 MB partitioned FAT32 disk image. The filesystem has one PNG in `LOGO/MISS_EX.PNG`. The visible logo is a decoy. Its alpha channel reveals `s3cr3t_kn0ng_rub`, which is a 16-byte repeating-XOR key rather than the flag. A sparse row at the bottom of the PNG contains the encrypted flag payload.

## Steps
1. Extract `logo.img` from `logo.zip`.
2. Identify the FAT32 partition at sector offset `2048`.
3. Use Sleuth Kit to list files: `fls -o 2048 -r -p logo.img`.
4. Extract inode `21`: `icat -o 2048 logo.img 21 > MISS_EX.PNG`.
5. Autocontrast the PNG alpha channel to reveal the key `s3cr3t_kn0ng_rub`.
6. Inspect row `y=1348`. Pixels at `x=618..822`, stepping by 3, carry seven selected bits each: `[R0, R4, G3, G5, B1, A2, A3]`.
7. Reorder each group with indices `(2, 5, 0, 4, 6, 3, 1)`, concatenate the bits, discard three framing bits, pack LSB-first, reverse the byte string, strip NUL padding, and remove the leading framing byte `8`.
8. This produces the Base64 payload `PmM3MUgfbwUxWwYKbAAqEUNfFUFXKywfXVcPCW9NSj0EAxQtAxk4Fg==`.
9. Base64-decode it and apply repeating-key XOR with `s3cr3t_kn0ng_rub` to recover the flag.

The partition and file can be verified manually with:

```bash
mmls extracted/logo.img
fls -o 2048 -r -p extracted/logo.img
```

## Reproduce
```bash
python3 FinalRound/Team_Work/Electric\ cut/solve.py
```

The solver extracts the original archive, locates `LOGO/MISS_EX.PNG` in the
FAT32 filesystem, writes the proof image and hidden Base64 payload, and prints:

```text
[+] FLAG: MPTC{k0n_khm3r_s0lv3d_st3gan0??_w0w_0mg}
```

## Flag
MPTC{k0n_khm3r_s0lv3d_st3gan0??_w0w_0mg}    
