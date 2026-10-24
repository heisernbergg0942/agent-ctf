# A Cabin Worth

## Category
Forensics (POCTF 2026 — Wave 2, FOR-110) — SQLite WAL recovery + passphrase decryption

## Summary
The supplied Joplin 2.14 profile is a decoy on disk: `database.sqlite` is a
single 4096-byte page with essentially no schema. The real database state lives
in `database.sqlite-wal` (38 frames, 16 pages). `deleted_items` names a note id
that no longer exists in `notes`; an older WAL frame still holds the notes-table
page containing that row. The row's body is empty but `encryption_applied = 1`
and `encryption_cipher_text` holds a base64 blob. The profile's `settings` table
documents the exact scheme, and the password hint ("my good widdle boy!") points
at Elena's dog, Horatio.

Chain: **WAL frame carving → deleted row → PBKDF2-HMAC-SHA256(200k) → AES-256-GCM
→ deleted note → flag**.

## Steps
1. Extract the ZIP and inventory: `database.sqlite` (4096 B, 1 page),
   `database.sqlite-wal` (156592 B), `database.sqlite-shm`, `version.txt`
   (`Joplin 2.14.20 (prod, linux)`), `README.txt`.
2. **Do not open the profile with `sqlite3` first** — opening checkpoints the WAL
   into the main DB and deletes it (or at least rewrites it), destroying the
   fragile evidence. Parse the WAL bytes directly.
3. WAL structure: 32-byte header (magic `377f0682`, page size 4096, salts) then
   38 frames of `24-byte frame header (pgno, dbsize, salt, cksum) + 4096-byte page`.
   Frames 25/35 (page 4 = `notes` leaf) and 37 (page 12) still contain the
   deleted id. The visible DB after checkpoint would only show 4 notes.
4. Walk SQLite table-leaf pages (`0x0d`): cell = varint payload length, varint
   rowid, record header (serial types) + values. Rowid 5 of the old page 4:
   - `id = 4b7c9e1f3a5b7c9e1f3a5b7c9e1f3a5b`
   - `title = "Delacroix — 06/28 confirmation"`
   - `body = ''`, `encryption_applied = 1`
   - `encryption_cipher_text = base64(...)` (1772 chars → 1329 bytes)
   The id matches `deleted_items.item_id` (`deleted_time` 1751326272000 =
   2025-06-30 23:31:12 UTC).
5. Read the `settings` table for the crypto parameters:
   ```
   note.encryption.algorithm   AES-256-GCM
   note.encryption.kdf         PBKDF2-HMAC-SHA256
   note.encryption.kdf_iterations  200000
   note.encryption.blob_layout salt(16) || nonce(12) || ciphertext || tag(16), base64
   note.password_hint          my good widdle boy!
   ```
6. Use the hint: the "good widdle boy" is **Horatio**, the dog from the other
   notes (kibble, chew toy). Password = `horatio`.
7. Decrypt: `key = pbkdf2_hmac('sha256', b'horatio', salt, 200000, 32)`,
   `AES-256-GCM(key, nonce).decrypt_and_verify(ct, tag)`.
8. Plaintext is the deleted Signal exchange with Delacroix; the working flag is
   quoted verbatim in Elena's reply.

## Reproduce
```bash
cd POCTF/Forensics/For2
python3 solve.py marchetti-2026-14-joplin-team-1486.zip
```
Standalone decryption of the carved blob (if already extracted):
```bash
python3 crack.py --blob ciphertext.b64 --password horatio
```
Artifact SHA-256: `54f7c1726276a8392766eecb3adb6b122865575970914a0fd7e2aa43073e8d14`

## Flag
`POCTF{110.1486.ZXCMXA3PCHAAXLYY.RRBQERMOTN63GPQDXBFXQ6FS3X}`

## Evidence / recovered note
```
From Delacroix (Signal, 06/28 22:14):
  "Your suspicion about the record is correct. There were eight, not seven.
   The eighth was scrubbed by the Committee — the participant did not return
   in the usual sense. ... The Meridian correspondence I sent you last month
   names the attending medium. ... Compare with the LSSF Circle roster from
   1892 ... Do not raise this with them over email. Do not raise it with them
   in their office. If they confirm it verbally, do not stay in the room
   afterwards."

My reply (Signal, 06/28 22:47):
  "... the working flag on my transcription is POCTF{110.1486....}. Meeting
   with her Wed. ... If she gives the same qualifier phrasing she uses in the
   monograph, that's it."
  [note deleted; not written after]
```

## Details preserved for later waves
| Item | Value |
|---|---|
| Deleted note id | `4b7c9e1f3a5b7c9e1f3a5b7c9e1f3a5b` |
| Deleted at | 2025-06-30 23:31:12 UTC |
| Password | `horatio` (dog; hint "my good widdle boy!") |
| Correspondence | Delacroix (Signal, 06/28) |
| Artefact thread | *eight, not seven* sessions; Committee scrubbed the eighth |
| Lead | Meridian correspondence names the attending medium (redacted everywhere) |
| Lead | LSSF Circle roster, 1892 — "shape of the redaction" |
| Lead | 1893 Bath session; the qualifier phrasing from the 1974 monograph |
| Missing resources | `SPR-Loan47-front-matter.pdf`, `Halberd_1974_monograph_ch3.pdf` (referenced, absent from `resources/`) |
| Cross-wave | Wave 1: `admin.pointeroverflowctf.com` rev_host anomaly, Hollis workstation vs hotel-laptop discrepancy, "eighth session lssf redacted" search term |
