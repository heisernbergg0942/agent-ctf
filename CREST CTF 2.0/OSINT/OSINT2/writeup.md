# Papertrail

## Category

OSINT / document metadata

## Summary

The cover memo says that only documents authored by the compromised account,
R. Chen, matter. Four DOCX files satisfy that rule. Their visible titles order
them as Internal Memo 1 through 4, while their core-property `description`
fields contain `frag=` Base64 fragments.

## Steps

1. Read `docProps/core.xml` in every DOCX package.
2. Keep only documents whose `dc:creator` is `R. Chen`.
3. Read each selected document's visible memo number and sort by it.
4. Concatenate the description fragments after removing `frag=` and Base64-decode.

The ordered source documents are `doc_03.docx`, `doc_05.docx`, `doc_02.docx`,
and `doc_04.docx`.

## Reproduce

```bash
python3 'CREST CTF 2.0/OSINT/OSINT2/solve.py'
```

## Flag

CREST{d0cx_c0re_pr0p3rt1es_ar3_m3t4d4t4_t00}
