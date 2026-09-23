# Mischenger

## Category
Web (FlagYard, medium, 190 pts) — Flask + Socket.IO REST/real-time hybrid

## Summary
"Professional Messaging Platform" with an *Export chats* feature. Three flaws chain into the
admin's private chat:

1. **Guessable identifiers** — every account's `user_id` is `md5("<registration timestamp>")`
   (`YYYY-MM-DD HH:MM:SS`), not a random value. Registering returns a JWT whose payload *is* that
   id, so the scheme can be confirmed offline.
2. **Information disclosure** — `GET /api/users/stats` (any valid token) leaks each user row's
   `first_registration`/`last_registration`; the seeded admin row is `2024-01-01 08:00:00`, so
   `admin_id = md5("2024-01-01 08:00:00") = 34fe3e505a9472469cbcc0bfa19103bd`.
3. **Socket.IO event IDOR** — `export_chats` takes `{user_id, export_type}` from the client and
   never checks that the socket's own session owns that id. The socket is authenticated by the
   Flask **`session` cookie** (set by `/api/auth/login`), so a normal account can ask for the
   admin's export. The handler replies `export_completed` with `chat_export_admin.csv`, which is
   then listed and downloaded through `/api/exports` and `/api/download/<id>` — a resource the chat
   API itself answers **403 Access denied** for.

The flag sits in the admin's "Admin Private Notes" chat as `🏁 FLAG: FlagY{...}`.

**Flag (this instance): `FlagY{da6cd321bd73543bdf947cd50ed3bf3a}`** — the public writeup's
`FlagY{97dfb21a87614ea4fefacd206da3e6cd}` is a different instance.

## Steps
1. **Register + login.** `POST /api/auth/register {username,email,displayName,password}` → 201 with
   a JWT; `POST /api/auth/login` → 200 with a fresh JWT **and** `Set-Cookie: session=…` (that
   cookie is what the Socket.IO layer trusts).
2. **Confirm the id scheme.** Decode the JWT payload: `{"user_id":"<32 hex>","exp":…}`. Compare
   against `md5(<server Date header, ±3 s>)` → exactly one second matches, e.g.
   `sha256`-style proof: `md5("2026-09-16 09:29:30") == 153512f93a1311592d30a1733e12a2a9` (my id).
3. **Leak the admin's registration time.** `GET /api/users/stats` with `Authorization: Bearer <jwt>`
   → `{"stats":[{"date":"2024-01-01","first_registration":"2024-01-01 08:00:00",…}]}`.
4. **Derive `admin_id`** = `md5("2024-01-01 08:00:00")` = `34fe3e505a9472469cbcc0bfa19103bd`.
5. **Socket.IO export (IDOR).** Connect (polling transport, sending our `session` cookie) and
   `emit('export_chats', {"user_id": admin_id, "export_type": "all"})` → event
   `export_completed {"filename":"chat_export_admin.csv","target_user":"admin"}`.
6. **Download.** `GET /api/exports` → export id → `GET /api/download/<id>` → CSV
   `1,Admin Private Notes,🏁 FLAG: FlagY{da6cd321bd73543bdf947cd50ed3bf3a},System Administrator (@admin),…`.

## Verification
* the id scheme was **re-verified three times** with three separate accounts (each `user_id` ==
  `md5` of its own registration second, single match in a ±3 s window);
* **negative control**: the same fresh account gets `GET /api/chats → {"chats": []}` and
  `GET /api/chats/1/messages → 403 {"error":"Access denied"}` — so the export path is a genuine
  authorization bypass, not a chat the account could already read;
* the flag was re-read by a **second, unrelated account** running the whole chain again
  (different session cookie, different `user_id`) → identical value
  `FlagY{da6cd321bd73543bdf947cd50ed3bf3a}` (30 s apart, so not cached from run 1);
* `/api/exports` is per-user (each account sees only the exports it triggered), while the CSV
  content is always the **admin's** chats — that mismatch is the vuln.
* `GET /api/exports` without a token → `401 {"error":"Token missing"}`, so the export workflow
  needs at least any authenticated account (which registration provides for free).

## Reproduce
```bash
cd FLAG_YARD/Mischenger
python3 solve_mischenger_local.py http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com   # full chain
python3 step1_recon.py   http://<host>    # premise check + stats leak + admin_id
python3 verify_read2.py  http://<host>    # second independent account, same flag
python3 verify_mischenger.py http://<host> # negative controls (403 on the chat API)
```
Requirements: `requests`, `python-socketio` (polling transport is enough; no websocket needed).
Public reference in `extracted/`: `fares_solve_mischenger.py` + `fares_Mischenger_Writeup.md`
(same chain; its flag is another instance's).

## Techniques
`TimestampDerivedGuessableId` (md5 of registration second) · `RegistrationTimeInfoLeak` ·
`SocketIoEventIdor` (`export_chats` trusts client-supplied `user_id`) ·
`ExportResourceIdor` (list/download with any token).

## Flag
FlagY{da6cd321bd73543bdf947cd50ed3bf3a}
