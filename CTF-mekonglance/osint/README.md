# OSINT — Playbook

Quick workflow for OSINT challenges. Answer is usually a location, identity, handle,
or hidden `LMC{...}` recovered from public sources.

## Workflow

1. **Read the prompt** — extract every seed: name, image, handle, URL, hash, date,
   coordinates. Log them in `_templates/notes.md`.
2. **Classify the seed type** and pick the tool:
   - image → reverse image search + EXIF/visual details
   - username → cross-platform enumeration
   - domain/IP → DNS + whois + history
   - text/quote → exact-phrase search + Wayback
3. **Enumerate** (see tool table) and record *evidence* (URL + screenshot) for every hop.
4. **Correlate** to the flag. For hidden flags, watch for stego in the images themselves
   (falls into forensics — hand off if needed).
5. **Record** — write `writeup.md` from `_templates/writeup.md`, update `STATUS.md`.

## Tool reference

| Task | Tool / technique |
|---|---|
| Reverse image | Google Lens, Yandex Images, TinEye |
| Image metadata | `exiftool`, `strings` |
| Username enum | `sherlock`, `maigret`, manual `site:` dorks |
| Domain/IP | `whois`, `dig`, `nslookup`, DNS history |
| Site history | Wayback Machine (`web.archive.org`), Google cache |
| Social | Twitter/X, Instagram, LinkedIn, GitHub, Reddit, TikTok |
| Search dorks | `"exact phrase"`, `site:`, `inurl:`, `filetype:` |
| Maps/geo | Google Maps, `overpass-turbo`, `exif` GPS, geohashing |
| Metadata scraping | `theHarvester`, `grep.app` (code), `viewdns.info` |

## Gotchas

- **Evidence first** — an OSINT solve must be reproducible; keep the URL + a screenshot
  per hop, not just the conclusion.
- **Hash/ID lookup** — try `md5`/`sha1` on an email or username; plaintext hash in a
  breach/username check often resolves directly.
- **Timestamp drift** — a "current" screenshot may be cached; cross-check with Wayback.
- **EXIF GPS** — many OSINT images still carry coords; run `exiftool` before any
  visual guesswork.

## Skill routing

Load `ctf-osint` for technique depth; `ctf-forensics` only if the flag is hidden
inside a file (stego) rather than found via public sources.
