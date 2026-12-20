# Chronos Anomaly

## Category
Forensics / NTFS MFT (timestomping and alternate data streams)

## Summary
The endpoint executed a hidden `C:\ProgramData\sysdiag.ps1` PowerShell script. Its recovered command reads the `syspulse.dat` alternate data stream on `C:\ProgramData\Diagnostics\diagtrack_cache.dat`. The file's `$STANDARD_INFORMATION` times were backdated, but its `$FILE_NAME` timestamps retained the 2026 creation activity. That retained FILETIME is the repeating XOR key for the base64 staging payload.

## Steps
1. Review Security and PowerShell Operational events. Process creation shows hidden PowerShell executing `sysdiag.ps1`; its encoded command identifies `diagtrack_cache.dat:syspulse.dat`.
2. Parse `$MFT` record `153662` to locate `ProgramData\Diagnostics\diagtrack_cache.dat` and its resident `syspulse.dat` ADS.
3. Compare timestamps: `$STANDARD_INFORMATION` is backdated to `2021-03-24`, while `$FILE_NAME` retains `2026-11-17 23:32:36.903603 UTC`.
4. Base64-decode the ADS data and XOR it with the little-endian eight-byte `$FILE_NAME` LastWrite FILETIME, repeated across the ciphertext.
5. Extract the flag from the recovered JSON staging payload.

## Reproduce
```bash
cd Armstrongctf/forensics/2
python3 -m py_compile solve.py
python3 solve.py chronos_anomaly.zip
```

## Flag
AJCCBC{mft_t1m3st0mp_4ds_hunt-faed7d39aa0e6c7222ce39fa48ef7f2f}
