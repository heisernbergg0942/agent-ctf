# Constellation

## Category

OSINT / graph analysis

## Summary

The brief describes a mutual-neighbor query: find the single account with a
direct connection to each of `kestrel`, `fennec`, and `quartz`. The only member
of the intersection is `nova_7`. Its bio is a Base64-encoded flag.

## Steps

1. Build an undirected neighbor set for each of the three named accounts.
2. Intersect the three sets, producing only `nova_7`.
3. Base64-decode that account's bio.

## Reproduce

```bash
python3 CTF7/Constellation/solve.py
```

## Flag

CREST{mutu4l_fr13nds_ar3_a_gr4ph_qu3ry}
