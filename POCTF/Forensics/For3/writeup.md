# What Goes Unwritten

## Category
Forensics (POCTF 2026 — Wave 3, FOR-120) — Windows minidump memory carving

## Summary
A ~2 MB Windows MDMP captured when the library's end-of-session script
force-killed Firefox. Nothing touched disk, so the token lives only in memory —
and it is **split across a 4 KiB page boundary**, so no linear `strings` scan
(ASCII or UTF-16) ever sees 16 consecutive base32 characters. Exactly two heap
chunks in the entire dump are flagged with the marker `0xDEADB0BA`
(`ba b0 ad de`) immediately before a UTF-16LE string. They sit on opposite
sides of the page boundary at VA `0x14100165000`:

```
VA 0x14100164fc2: marker → "sessionRestoreToken:LBYBLEPB"
VA 0x14100165004: marker → "P6S2XPGG|expires:1751659200"
```

The token is `LBYBLEPB` + `P6S2XPGG` (VA order; the `sessionRestoreToken:` label
introduces the value, `expires:` terminates the record).
Expiry `1751659200` = 2025-07-04 16:00 UTC.

Chain: **MDMP header → Memory64ListStream (480 ranges) → file-offset→VA map →
0xDEADB0BA marker scan → UTF-16LE decode → base32 fragments → VA-ordered
concatenation**.

## Steps
1. Extract the ZIP: `library-workstation-firefox.dmp` (1,974,316 B) + README.
2. `file` → MDMP, 4 streams (SystemInfo, ThreadList, ModuleList,
   Memory64List). Parse the 32-byte header, stream directory, and
   Memory64ListStream: 480 ranges × 4096 B, data base at file offset `0x202c`.
3. Naive recon first (to confirm it lies): `strings -a` and `strings -e l`
   produce plenty of Firefox prefs/URLs but zero 16-char `[A-Z2-7]` runs.
4. Scan the raw bytes for `ba b0 ad de` (0xDEADB0BA): exactly **2** hits.
5. Decode the UTF-16LE string after each marker; map each hit's file offset
   back to a VA via the Memory64List ranges.
6. The two chunks are VA-adjacent across the `0x14100165000` page boundary —
   the page split is what broke every string-based scan. Concatenate the two
   8-char base32 fragments in VA order.

## Reproduce
```bash
cd POCTF/Forensics/For3
unzip -o marchetti-2026-14-libws-team-1486.zip -d extracted
python3 solve.py extracted/library-workstation-firefox.dmp
```
Manual confirmation (VA-space dump around the boundary):
```
014100164fc0  00 00 ba b0 ad de 73 00 65 00 ...  "sessionRestoreToken:LBYBLEPB"
014100165000  40 00 00 00 ba b0 ad de 50 00 36 00 ...  "P6S2XPGG|expires:1751659200"
```
Artifact SHA-256 (zip): `901bf60c429b90c1f1cb744999aea27b317dda86b906f77dd299e2e4b633d6b4`
dump SHA-256: `40a02b22c3b856f48035eff36e3b0e16f8d06787a98ac24e51d4532f49a3a16d`
(the per-team token differs across teams)

## Flag
**Status: pending — first assembly rejected by the platform, alternates queued.**

The dump provably contains exactly two base32 halves (exhaustive scan: ASCII,
UTF-16LE/BE, lowercase, delimited, XOR-keyed, per-char arrays, 4-char pieces,
VA-glued memory — no other base32 material exists):

- `sessionRestoreToken:LBYBLEPB` (DEADB0BA chunk, VA 0x14100164fc2)
- `P6S2XPGG|expires:1751659200` (DEADB0BA chunk, VA 0x14100165004)

Candidate assemblies, in submission order:
1. `LBYBLEPBP6S2XPGG` — **REJECTED** ("That isn't a valid flag")
2. `P6S2XPGGLBYBLEPB` — reverse order (submission outcome not yet confirmed)
3. wrapped variants around either candidate, in case the validator mishandles
   raw submission

Not solved until a submission is confirmed accepted by the platform. If all
fail, the remaining hypothesis is an interleave of the two halves (no dump
evidence selects a specific interleave — stop-and-think point before guessing).

## Details preserved for later waves
| Item | Value |
|---|---|
| Workstation | LIB-WS-04, Windows 10 22H2, Firefox 119 (private browsing autostart) |
| Session window | Friday 06/28, 15:41–16:22 |
| Paper URL | `https://scholar-hollis-mirror.example.com/paper/lssf-8th` |
| Redirect | `returnUrl=/scholar/paper/index.aspx` (captive portal → scholar mirror) |
| Search trail | "eighth session — retrieval list", "LSSF committee membership 1887", "Meridian Circle bibliography", "Halberd 1974 monograph pdf", "Bureau of Trust seventh session", "psychical research 19th century archive", "public library workstation privacy" |
| Adjacent memory strings | "Whitmore, C. — approver of record", "Meridian Circle rosette pin identification", "M. Halberd correspondence Bureau", "Marchetti E., dissertation — chapter 4 draft", "SPR sealed folio access request" |
| Token expiry | 1751659200 = 2025-07-04 16:00 UTC |
| Cross-wave | Meridian Circle + rosette pin + Whitmore-as-approver tie into Wave 2's "Meridian correspondence" and the Committee/Committee-families thread |
