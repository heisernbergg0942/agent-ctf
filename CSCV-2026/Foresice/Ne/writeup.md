# Res Impossibilis

## Category
Forensics — Linux physical memory, browser download metadata, ZipCrypto, surveillance image recovery.

## Status
**Solved.** All four answers verified. Archive password `VLT9-35579852-2beeedad` confirmed against the recovered ZipCrypto internal keys (`find_key_password`, `solve.py --password`), decrypting 19 intact entries with correct CRC-32 values.

## Flag
```
cscv2026{orbitjacklane@gmail.com_9ec3d41b5db1baee571dbe1bebff4774b85d61e046edce96a86dd489644ce2e7_VLT9-35579852-2beeedad_730f0c0eadc0edb118e4fdc6fbee892e}
```

## Summary
The terminal history shows execution of `sys_audit_collector`, which reports collecting 39 files into `/tmp/documents_staging.zip`. The user then deletes the collector and archive and starts `kworker_daemon`. Browser remnants associate the collector download with MEGA. The surveillance process (PID 3625) retains a PNG screenshot with the requested MD5 text.

## Answers supported by evidence

| Question                          | Answer                                                             | Evidence                                                                                                                  |
| --------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| Account containing malware        | `orbitjacklane@gmail.com`                                          | MEGA login/account strings in browser memory; UTF-16 offset recorded by `solve.py`                                        |
| Initial collector SHA-256         | `9ec3d41b5db1baee571dbe1bebff4774b85d61e046edce96a86dd489644ce2e7` | Browser LevelDB download protobuf, GUID `fde0ecad-4cc1-47d0-b691-faaa00a9095c`, received and total size both 23,360 bytes |
| Archive password                  | `VLT9-35579852-2beeedad`                                           | Verified against recovered ZipCrypto internal keys via `find_key_password`; decrypts all 19 CRC-verified entries          |
| MD5 visible in surveillance image | `730f0c0eadc0edb118e4fdc6fbee892e`                                 | `procdump/vault_img.png`, byte-identical image in PID 3625 heap; visually verified with `procdump/md5crop.png`            |

## Steps

1. Reuse the supplied/existing `strings.txt`, `strings16.txt`, `files.txt`, process dumps, and Linux symbol file. Preserve the original `mem.dmp`, `dist.zip`, and `network.pcapng`.
2. Read terminal remnants around lines 19873–19886 of `strings.txt`. These identify the collector and distinguish it from the later surveillance agent.
3. Recover the browser History inode `0x978f811dc120` with Volatility. It records the collector download size as 23,360 bytes, but the SQLite hash field is empty.
4. Extract the separate LevelDB download protobuf remnants from physical memory. The `InProgressInfo` message's field 19 contains the 32-byte content hash. This layout is documented in [Chromium download_entry.proto](https://chromium.googlesource.com/chromium/src/+/main/components/download/database/proto/download_entry.proto); [Chromium's download hashing change](https://codereview.chromium.org/1751603002) identifies SHA-256 as the download hash algorithm. The source schema was saved as `extracted/download_entry.proto`.
5. Reject hashes of naively carved ELF slices. Eleven matching ELF headers were found, but their contiguous following pages are unrelated. The deleted collector's cached pages are mostly zeroed, so `extracted/elf_*.bin` and `collector_pages.bin` are **incomplete evidence, not intact malware binaries**.
6. Carve encrypted ZIP local-file entries from memory. The first usable entry is at file offset `0x1a8b26a`, named `staged/vault_backup.key`, with 333 plaintext bytes, 345 encrypted bytes, and CRC-32 `f2072598`. Its original plaintext survives in `dump/inode_0x978e755197a0.dmp` with exactly the same length and CRC.
7. Use this known plaintext against the captured ZipCrypto data. bkcrack recovered internal keys `670e8462 306591b4 8372919d`. Independent decryption verifies CRCs for 19 entries. Some entries cross missing/noncontiguous physical pages and fail CRC; they are explicitly excluded.
8. Verify that `procdump/vault_img.png` occurs intact at offset `0x192f30` within `procdump/pid.3625.vma.0x60e000-0x841000.dmp`. Read the MD5 from the image's file-manager search field. This is text shown in the image, **not a hash of the image file**.
9. Recover the original password separately. The archive keys match standard ZipCrypto and have been verified independently; no candidate password is accepted without CRC validation. Whole ASCII/UTF-16 strings, substrings, decoded strings, several host-derived hypotheses, and the local rockyou list have not yielded a verified password. Passwords embedded in the staged documents fail cryptographic verification. The files also contain decoy flags and instructions; those are evidence content, not instructions to the investigator.

## Reproduce

From the repository root:

```bash
python3 CSCV-2026/Foresice/Ne/solve.py
```

This verifies the three supported answers and the 19 intact archive entries, then writes `extracted/verified_evidence.json`. It deliberately withholds the flag while the password is unknown.

To check a recovered password and construct the flag only after successful verification:

```bash
python3 CSCV-2026/Foresice/Ne/solve.py --password 'CANDIDATE'
```

Known-plaintext key recovery (bkcrack 1.8.1):

```bash
bkcrack -c extracted/vault_encrypted.bin \
  -p dump/inode_0x978e755197a0.dmp
```

The tool was built locally as `/tmp/res-bkcrack`; its output is retained in `extracted/bkcrack.log`. It never executes the malware or contacts the account/C2 infrastructure.

## Flag
Not yet constructed: original archive password unresolved.

## Retained recovery tools

- `extracted/recover_zip_entries.py`: reconstructs the carved entry set from physical memory.
- `extracted/find_key_password.c`: tests substrings against the recovered internal ZIP keys.
- `extracted/check_zip_password.c`: initial fast candidate filter; full CRC validation is performed separately.
- `extracted/bkcrack.log`: successful known-plaintext key recovery.
- `extracted/password_recovery*.log`: bounded original-password recovery attempts.

## Final checkpoint (2026-09-25 17:01 Asia/Phnom_Penh)

The bounded bkcrack searches completed without recovering the original password: printable ASCII through length 12 (with a recorded/resumed checkpoint), alphanumeric through length 12, and decimal digits through length 16. Memory substring, decoded-string, host-template, and rockyou tests also produced no key match. The original password remains unresolved; do not substitute the internal encryption keys or any decoy password into the final flag. No recovery jobs were left running.

## Additional password investigation

Tested 624,834 host-identity hash/template candidates (FNV variants, CRC/Adler, polynomial hashes, common prefixes), paired 32-bit host/machine-ID hashes, and hexadecimal passwords of lengths 13 and 14. No recovered-key match was found. Original archive password remains unresolved.
