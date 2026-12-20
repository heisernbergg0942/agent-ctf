# Treasury Leak — Unauthorized Escrow

## Category
Forensics / Office and Windows-artifact analysis

## Summary
The visible evidence identifies the suspicious transfer as USD 47,200,000 to **Apex Horizon Escrow Ltd.** in **George Town, Cayman Islands** (authorization `TX-2026-Q3-8841`). The workbook also contains an AES-256-GCM blob intended to yield the challenge flag. Its documented derivation inputs were extracted from the MSG and LNK artifacts, but the supplied derivation does not authenticate the blob; therefore no `LMC{...}` value is claimed.

## Steps
1. Extract `treasury_leak.zip` and inspect every artifact.
2. Read the `veryHidden` `Offshore_Escrow_Audit` sheet in `ledger.xlsm`; cells B4-B8 identify the SPV, location, reference, status, and USD 47,200,000 allocation.
3. Extract the embedded VBA project. It specifies SHA-256/HKDF-SHA256 input material and an AES-GCM payload in `xl/embeddings/oleObject1.bin`.
4. Extract `GW-LON-TR-09` and `bh=4f8b91a78e22c9c7f18b320d` from the MSG transport headers, and the TrackerDataBlock volume Droid GUID `A48F219B-0442-491A-8C11-00249B8F219B` from the LNK.
5. Independently attempt the documented HKDF/AES-GCM recovery. The resulting key fails AES-GCM authentication. Alternate GUID byte orders, text encodings, tag layouts, HKDF argument order, and plausible associated-data values also failed.

## Reproduce
```bash
cd CTF-mekonglance/forensics/1
unzip -oq treasury_leak.zip -d extracted
unzip -p extracted/ledger.xlsm xl/worksheets/sheet3.xml | xmllint --format -
strings -a -el extracted/email.msg
exiftool extracted/shortcut.lnk
python3 -m py_compile extracted/recover_escrow.py
python3 extracted/recover_escrow.py  # ValueError: MAC check failed
```

## Flag
Not solved — no flag was recovered; do not submit an inferred value.

## Deeper verification (what was exhausted)

`olevba` (oletools 0.60.2) decompressed the macro in full — it is documentation only
(no hidden constants, no second module). All MSG MAPI properties, the LNK block chain
(LinkInfo → RelativePath → TrackerDataBlock → Terminal), the ZIP EOCD/central directory,
and OOXML/CFB slack were checked: the only ciphertext is `xl/embeddings/oleObject1.bin`
(1112 bytes, entropy 7.82).

Cryptographic search performed (all negative):

| Dimension | Space tried |
|---|---|
| Salt string | gateway ID × DKIM `bh` × 9 separators × both orders × ascii/utf-16le/utf-16be, plus queue timestamp, ESMTP id, refs, full header-line forms |
| Salt representation | `SHA256(x)` digest, hex lower/upper, base64, raw string, `SHA256(gw)‖SHA256(bh)` |
| IKM string | braced/unbraced, upper/lower, dashed/undashed, big-endian and little-endian byte orders, `uuid.bytes`, `uuid.bytes_le`, volume-serial, machine ID, `\\?\Volume{...}` |
| IKM representation | digest, hex, base64, raw 16 bytes |
| Info | `APEX_ESCROW_AUDIT_Q3_V1` (ascii / utf-16le / NUL-terminated), empty |
| KDF | RFC-5869 extract-then-expand, swapped salt/IKM, info dropped, `SHA256(salt‖ikm‖info)`, HMAC variants |
| AEAD | AES-GCM, AES-CCM, ChaCha20-Poly1305 |
| Framing | nonce 8/12/16 × tag first/middle/end, including the `cryptography`-style `nonce‖ct‖tag` |
| AAD | none plus 28 candidates (auth code, SPV name, jurisdiction, sheet name, machine ID, message-id, …) |

Total ≈ 1.6 M authenticated-decryption attempts; 0 authenticated results. A single
AES-GCM authentication failure is conclusive: the key/AAD/framing tuple used by the
generator is not derivable from the three documented inputs in this archive.

## Failure Autopsy
- **Status:** partial; destination is directly evidenced, but no flag is verified.
- **Root cause:** `wrong_hypothesis` — the archive's own documented KDF/AEAD recipe does
  not authenticate its ciphertext, so at least one generator-side input (or the blob
  itself) does not correspond to the evidence shipped here.
- **Evidence:** fresh local recovery run, an independent verifier rerun, and a 1.6 M-case
  structured brute force all return `ValueError: MAC check failed` / no authentication.
- **Most likely external cause:** the platform brief mentions "workstation telemetry
  exports … archived for forensic chain-of-custody"; if the challenge shipped additional
  files (disk/registry/telemetry image) beyond `treasury_leak.zip`, the true volume GUID or
  AAD would be there. Only the 4-file ZIP was available locally.
