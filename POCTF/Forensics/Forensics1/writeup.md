# Everything Left Open

## Category
Forensics (POCTF 2026 — Wave 1, FOR-100)

## Summary
A minimal Firefox profile was recovered from an unlocked workstation whose last
active tab was an SPR provenance form, interrupted mid-entry. Firefox had
`browser.sessionstore.resume_from_crash` enabled, so the unsubmitted form state
survived in `sessionstore-backups/recovery.jsonlz4`. That file is a `mozLz40`
container: an 8-byte magic (`mozLz40\0`), a 4-byte little-endian uncompressed
size, then a raw LZ4 block starting at **offset 12**. Decompressing from
`raw[12:]` and parsing the JSON exposes
`windows[0].tabs[0].entries[0].formdata.id.artifact-flag` — the flag the user
was about to submit.

Note: the flag is baked into a **per-team** artifact
(`left-open-profile-team-<teamid>.zip`); the value below was recovered from this
team's own zip (team-1486), not copied from a public writeup.

## Steps
1. `sha256sum` the artifact and inventory the ZIP — it contains only
   `places.sqlite`, `logins.json`, `formhistory.sqlite`,
   `sessionstore-backups/recovery.jsonlz4`, `prefs.js`, `README.txt`.
2. Read `README.txt` (chain of custody, docket `MARCHETTI/2026-14`, subject
   E. Marchetti) and `prefs.js`:
   - `browser.startup.page = 3` (restore previous session)
   - `browser.sessionstore.resume_from_crash = true`
   → session-recovery data is live, not stale.
3. Enumerate the other stores for context/timeline:
   - `places.sqlite`: progression Profile Manager → LZ4 → SPR → Marcus Yee
     dissertation → Hollis LSSF Papers → Session Records → SPR Catalogue →
     `lssf apparatus provenance` (id 99, `rev_host` reversed to
     `admin.pointeroverflowctf.com`, frecency 2000).
   - `moz_bookmarks`: `flag draft (do not lose)`.
   - `formhistory.sqlite`: `eighth session lssf redacted`,
     `e.marchetti@hollis.edu`, `halberd office hours wednesday`.
   - `logins.json`: base64 (not NSS-encrypted) creds for `hollis.edu` and
     `pastebin.com`; `timeLastUsed` matches the final provenance visit.
4. Decode `recovery.jsonlz4`: verify `mozLz40\0` magic, read the 4-byte LE size
   at bytes 8–12, `lz4.block.decompress(raw[12:], uncompressed_size=size)`,
   `json.loads`.
5. Pull the pending form state from `formdata.id.artifact-flag`.

The common failure mode is decompressing from `raw[8:]`, which leaves the size
field inside the LZ4 input and aborts decompression.

## Reproduce
```bash
cd POCTF/Forensics/Forensics1
python3 solve.py left-open-profile-team-1486.zip
```
One-liner equivalent (verified independently, straight from the ZIP):
```bash
python3 -c "import lz4.block,json,zipfile; z=zipfile.ZipFile('left-open-profile-team-1486.zip'); d=z.read('k-vance-profile/sessionstore-backups/recovery.jsonlz4'); s=int.from_bytes(d[8:12],'little'); print(json.loads(lz4.block.decompress(d[12:],uncompressed_size=s))['windows'][0]['tabs'][0]['entries'][0]['formdata']['id']['artifact-flag'])"
```
Artifact SHA-256: `a517978849df27ff079e81beb55e7e2a39b5da75d87e40709c00de50988ce8d4`

## Flag
`POCTF{109.1486.NDR3PO7HTNC3K5DC.OCYDES7VPJBHMDBT5LHJ7ROSWD}`

## Details preserved for later waves
The challenge text says "pay attention to the details, just in case" — these
anomalies are deliberate leads, not noise:

| Item | Value |
|---|---|
| Workstation | `hollis-office-desktop-elena` |
| Analyst | `K. Vance` |
| Subject / docket | `E. Marchetti` / `MARCHETTI/2026-14` |
| Chain of custody | 2026-06-29 |
| Location discrepancy | briefing says *hotel laptop*; artifact says *Hollis University office workstation* |
| places.sqlite anomaly | id 99, frecency 2000, `rev_host` = `admin.pointeroverflowctf.com` (does not resolve) |
| Search trail | `eighth session lssf redacted`, `halberd office hours wednesday`, `marcus yee dissertation liminal` |
| Bookmark | `flag draft (do not lose)` → Hollis LSSF Papers |
| Credentials (synthetic) | `e.marchetti@hollis.edu` / `MnDayW3dnesd@y7`, `anon-analyst` / `hunter2` |
| Session timestamp | 2026-07-01T16:56:29Z |
