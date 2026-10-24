# For1

## Category
Forensics / Crypto

## Summary
The seized artifact contains an Android APK, its preferences, and a SQLite
database with a WAL. The APK's constants identify the SQLite WAL magic and
contain the application's hidden `SECRET_MESSAGE`. Reconstructing the first
committed WAL page also exposes a deleted sequence of Base64 one-byte chat
messages, confirming that the live database intentionally replaced evidence.

## Steps
1. Verify `artifact.zip` against the supplied SHA-256.
2. Extract `chatapp.apk`, `chatapp.db`, `chatapp.db-wal`, and the preferences.
3. Decompile or inspect `classes3.dex`. `Constants` contains:
   - `ORDER_XOR = 931071618`, equal to SQLite WAL magic `0x377f0682`.
   - `SELECT_MOD = 3` and a fixed nonce.
   - `SECRET_MESSAGE = sqlite3_forensics_2026`.
4. Reconstruct WAL frame 0 over database page 2215. The historical snapshot
   restores message IDs 888 through 919 as Base64-encoded single bytes; those
   rows are absent from the final committed database state.
5. Wrap the recovered `SECRET_MESSAGE` in the required flag format.

## Reproduce
```bash
python3 CSCV-2026/Final/Crypto/FOren/For1/solve.py
```

For WAL inspection:
```bash
python3 CSCV-2026/Final/Crypto/FOren/For1/analyze_wal.py
```

## Flag
`CSCV2026{sqlite3_forensics_2026}`
