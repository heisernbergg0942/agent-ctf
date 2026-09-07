# Fatcat

## Category

Forensics / Image steganography

## Summary

The PNG contains 16 solid painted circles. Each circle's red, green, and blue
values are ASCII character codes, yielding three characters per circle. Reading
the circles left-to-right and top-to-bottom reconstructs the real flag. A green
channel LSB string containing `fak3_flag` is an intentional decoy.

## Steps

1. Confirm the PNG is structurally valid with `file`, `exiftool`, and
   `pngcheck -vt`.
2. Run `zsteg -a ah_plam.png`. The green LSB result explicitly identifies
   itself as a fake flag.
3. Sample one pixel from the flat center of each painted circle. For example,
   RGB `(77, 80, 84)` decodes to `MPT`, while `(67, 123, 106)` decodes to
   `C{j`.
4. Concatenate all 16 ASCII triples in visual reading order.

## Reproduce

```bash
python3 solve.py ah_plam.png
```

Expected output:

```text
[+] FLAG: MPTC{j0ng_dak_Steganography_0y_k0n_khm3r_l3ng!!}
```

## Flag

`MPTC{j0ng_dak_Steganography_0y_k0n_khm3r_l3ng!!}`
