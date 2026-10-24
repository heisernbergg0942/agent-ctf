# Meridian Labs DNS Leak

## Category

OSINT

## Summary

The zone contains plausible-looking TXT records, but only the records whose
`serial_ref` is confirmed by the operations changelog are trustworthy.  Their
`frag=` values are ordered by the matching serial number and concatenate to a
Base32 string.

## Steps

1. Index the changelog as `host -> change_serial`.
2. Retain a zone record only when its `serial_ref` exactly equals the serial
   recorded for the same hostname.
3. Sort the five matching records by serial number.
4. Remove `frag=` from each value, concatenate, then Base32-decode the result.

The trusted serials are `2024010209`, `2024010268`, `2024011069`,
`2024012279`, and `2024012711`.

## Reproduce

```bash
python3 CTF7/MeridianLabsDNS/solve.py
```

## Flag

CREST{z0n3_tr4nsf3rs_ar3n7_supp0s3d_t0_b3_publ1c}
