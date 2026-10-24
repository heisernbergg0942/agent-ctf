---
name: ctf-web-upload-extension-bypass
description: Use when upload filters allow homoglyph extension bypass.
---
# Upload Extension Filter Bypass (Unicode homoglyph) -> Webshell as root

Proven on: CNCC BEAM, CEO (FrankenPHP).

## When
An upload rejects filenames ending in `.php` but only checks literal ASCII
bytes — e.g. `'.php' in name` or suffix compare.

## Bypass with a homoglyph dot
Replace the ASCII `.` with U+FE52 (SMALL FULL STOP) or an Arabic dot so the
check misses it but the runtime (PHP on Linux) still resolves it as `.php`:
```
zz_shell﹒php
# materialize as the UTF-8 bytes of U+FE52, NOT the literal ascii '.'
```
A file stored as `a﹒php` executes like `a.php` (the FS normalizes NFD /
Linux treats the homoglyph as a regular name char, and PHP parses the ending
`.php`).

## To get authenticated (phishing narrative)
If a naive “whitelist” app keeps you out, the intended path may be social/phish:
reuse the phished admin creds from the challenge story (`admin:...`). A
successful login = `302` + a fresh session cookie (failure = `200` + error).

## After the shell
Upload webshell trust on FrankenPHP → it runs as root → `cat /app/flag.txt`.

## Pitfall
- Only works when the server-side check is byte-exact and the runtime doesn’t
  share that check; always confirm by re-GETing the uploaded path.
- Don’t only test `.php` — test `.php5`, `.phtml`, and filename-ending tricks.
