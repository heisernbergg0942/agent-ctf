# Siltware

## Category
Reverse Engineering (Android APK / JNI)

## Summary
The APK imports a 132-byte `SW` cassette and simulates it through a native
library. Most visible `FLAG{...}` strings are decoys. Reversing the JNI
certificate routine shows that it FNV-1a-hashes the first 24 final-state words
and only decrypts its certificate for digest `0x2499e288`. A valid cassette was
recovered and locally produces `FLAG{tide_paddy_monsoon_7175700d}`.

## Steps
1. Extract `siltware.apk`; inspect `classes2.dex` and `lib/*/libsilt.so`.
2. `Cassette.parse` requires `SW 0x40`, a 128-byte payload, matching XOR byte,
   and record attribute bytes with upper three bits clear.
3. Reverse `Calibrator.run`, native `Core.a`, and native `Core.b`. `Core.b`
   applies FNV-1a to 24 little-endian state words and compares `0x2499e288`.
4. Use the recovered cassette in `solve.py`; it passes the format checks and
   yields the native certificate below.

## Reproduce
```bash
cd CTF-mekonglance/reverse/Siltware
python3 -m py_compile solve.py
python3 solve.py --show-cassette
```

## Flag
Not solved — the designated validator denied the locally recovered certificate
and no final competition flag was received.

## Remote Verification Status
**Partial — not remotely solved.** The designated target was contacted only at
`47.131.225.172:32002` with bounded normal submissions. Its `SUBMIT` command
denied both the recovered local certificate and its `LMC{...}`-wrapped form;
the raw/base64 cassette was not an accepted command grammar. No `LMC{...}`
flag was received, so the local certificate is not claimed as a final flag.

## Failure Autopsy
- **Root cause:** `wrong_hypothesis`.
- **Evidence:** fresh native recovery produced the certificate above, while the
  remote validator replied `DENIED` to `SUBMIT FLAG{tide_paddy_monsoon_7175700d}`
  and `SUBMIT LMC{tide_paddy_monsoon_7175700d}`.
