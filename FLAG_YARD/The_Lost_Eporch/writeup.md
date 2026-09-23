# The Lost Epoch

## Category
Forensics — ext2 deleted-file recovery, process core analysis, and reference-binary reverse engineering.

## Status
**Verified solved.** A fresh run from the original ZIP verifies the manifest and all four fragments with AES-256-GCM, then verifies the assembled flag against the authenticated manifest's SHA-256 digest. Platform submission was not performed.

## Summary
The salvaged ext2 volume contains five deleted v4 sealed records and a Python daemon core dump holding the rotation token. Recover the deleted records, extract the uniquely sentinel-delimited token, then decrypt the manifest and its four fragments. The crucial input mapping is that the **record basename is the scrypt password**, while the **rotation token or fragment seed is appended to the salt**. Earlier attempts inverted these roles and therefore failed authentication.

The plaintext v2 records under `/tmp/sealed/` are deliberate decoys. Their digest self-validates, but the migration notes explicitly mark them obsolete.

## Steps
1. Unpack `The_Lost_Epoch.zip`, then `audit.ext2.7z`, yielding a 16 MiB ext2 image named `AUDITVOL`.
2. Recover allocated and deleted files with `tsk_recover -e`. The deleted records are:

   | Inode | Epoch | Basename |
   |---|---|---|
   | 47 | 7 | `manifest.sealed.v4` |
   | 48 | 17 | `session.sealed.v4` |
   | 49 | 31 | `client.sealed.v4` |
   | 50 | 42 | `host.sealed.v4` |
   | 51 | 73 | `factotum.sealed.v4` |

3. Search `/var/lib/audit/rotation_daemon.core` for `<<<BELL-LABS-AUDIT-V4-ROTATION-TOKEN-BEGIN>>>`, followed by exactly 32 bytes and `<<<BELL-LABS-AUDIT-V4-ROTATION-TOKEN-END>>>`. Exactly one occurrence qualifies. The token is:

   ```text
   f88cbc9f59b949a698c91756f5cad13782ae7e5d379fb8401e76d5a112b92e6e
   ```

4. Reverse `/usr/lib/v4_unseal`. Its record format and cryptographic construction are:

   ```text
   record = LE32(0x9c704d1c) || LE32(inner_length) || nonce[12] || ciphertext || tag[16]
   UUID   = aabbccddeeff00112233445566778899 (16 raw bytes)
   salt   = UUID || BE32(epoch) || role || secret
   key    = scrypt(basename.encode(), salt, N=131072, r=8, p=1, dklen=32)
   AAD    = LE32(epoch)
   cipher = AES-256-GCM
   ```

   For the manifest, `role = b"v4:manifest"` and `secret = rotation_token`. For each fragment, `role = b"v4:fragment"` and `secret = bytes.fromhex(seed)` from the authenticated manifest.

   The reference executable's input wrapper is:

   ```text
   LE32(0x4e553456) || LE32(len(basename)) || LE32(epoch)
   || LE32(is_manifest) || LE32(len(secret)) || LE32(len(record))
   || basename || secret || record
   ```

   Its first variable-length buffer is the basename, not the secret. The second buffer is the secret, not an unknown public salt value. This is the detail that resolves the earlier stalled investigation.

5. Authenticate and decrypt the manifest. Its `fragment_kdf_seeds` entries are:

   | Basename | Epoch | Seed |
   |---|---|---|
   | `session.sealed.v4` | 17 | `14f193b410e46eb34a155735140dd7a6` |
   | `client.sealed.v4` | 31 | `7a577655c82dc2ca5628f3d92aa8fb4f` |
   | `host.sealed.v4` | 42 | `ef62802f1821b3fdbc189f68def60f5e` |
   | `factotum.sealed.v4` | 73 | `8dbb93997d4d3e82daca6c74f000e015` |

6. Authenticate and decrypt all four fragments. Order by `fragment_idx`, concatenate their `data` fields, and apply the manifest's wrapping template:

   ```text
   1: 7a3f9c2e
   2: 1d5b8a4e
   3: 6f0c3d7b
   4: 9a2e5f1c
   ```

7. Verify the complete wrapped string against the manifest digest:

   ```text
   SHA256(FlagY{7a3f9c2e1d5b8a4e6f0c3d7b9a2e5f1c})
   = 08f1ce47378363dbc21c28aa27576b55f837d2faab491e2a92b3d535f6335f5c
   ```

## Reproduce
Requires `7z`, Sleuth Kit (`tsk_recover`), and Python `pycryptodome`.

```bash
cd /home/kali/Documents/CTF-SanBox/FLAG_YARD/The_Lost_Eporch
python3 solve.py
# Or pass an archive/image explicitly:
python3 solve.py The_Lost_Epoch.zip
```

The solver uses a fresh temporary directory for every extraction, leaves the original evidence unchanged, and writes authenticated plaintexts, `proof.json`, and `flag.txt` under `extracted/verified/`. The run transcript is `extracted/verified_run.log`. The previous partial writeup is preserved as `extracted/previous_partial_writeup.md`.

## Verification (independent)
Two independent paths, both re-run on 2026-09-16:

1. **From-scratch chain check** — `python3 verify_independent.py` (written from scratch, not
   derived from `solve.py`). It re-derives the token by the sentinel rule, cross-checks it against
   the `TOKEN_HEX=` entry inside the same core dump, authenticates the manifest tag, reads
   `fragment_kdf_seeds`, authenticates all four fragment tags, concatenates by `fragment_idx`, and
   compares the assembled string's SHA-256 with the digest the manifest itself declares:
   `PASS ×11 → VERIFIED  FlagY{7a3f9c2e1d5b8a4e6f0c3d7b9a2e5f1c}`.
2. **Fresh end-to-end run from the original ZIP** — `python3 solve.py The_Lost_Epoch.zip` from a
   clean directory (temp extraction, nothing reused): unique token at core offset `0x49f75d`,
   5/5 GCM tags verified, digest verified, flag printed.

The decoy `FlagY{c0ffee00deadbeef1234567890abcdef}` was **not** submitted: its self-validating
digest is documented as intentional bait. Platform submission was not performed by the agent.

## Flag
```text
FlagY{7a3f9c2e1d5b8a4e6f0c3d7b9a2e5f1c}
```
