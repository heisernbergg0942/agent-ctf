# NOSJ — Work Notes (Insane, WEB, SAFCSP / FlagYard)

## Target
- URL pattern: `http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com` (instance EXPIRES ~30-45min; nginx 404 = dead, need fresh URL from user)
- Flag format: `FlagY{...}` (platform)

## App Map (confirmed live)
| Route | Methods | Behavior |
|---|---|---|
| `/` | GET | home, links to register/login |
| `/register/buyer` | GET/POST | POST JSON: needs truthy `username`+`password` (ANY types OK, no schema!). 302 → `/buyer/invite`. Extra fields accepted |
| `/login/buyer` | GET/POST | JSON only (415 on form). Sets Flask session `{"role":"buyer","user":<username as-is>}` |
| `/buyer/invite` | GET/POST | GET=form. POST JSON `{invitation: ...}` → wrong = 400 `Invalid invitation code.` (any type). Non-JSON → 415 (Flask get_json). `[]` body → 500 |
| `/register/seller` | GET/POST | Manual json.loads (ANY content-type OK!). jsonschema: username/password/bio strings + `activated` boolean ALL required. Extra props allowed. `activated:true` → 403 `You cannot set 'activated' to true.` Success: 200 `Seller registration completed.` (no session) |
| `/login/seller` | GET/POST | JSON only. unknown OR wrong pw → 403 `Login failed. Check your credentials.` known+right pw+inactive → 403 `Login failed. Seller account is not activated.` active → 302 `/seller/dashboard` |
| `/seller/dashboard` | GET | needs seller session else 302 `../` (FLAG likely here) |
| `/logout` | GET | 302 `/` |

## Key Findings / Eliminated Paths
1. **activated check is any-pair based**: fires for `true` in ANY position of duplicate keys AND for `"activ\u0061ted":true` → parsed-pairs hook model. Dict stored = last-wins. Duplicate-key bypass DEAD.
2. **No NoSQL operator injection** on login/invite (values cast to str or custom store).
3. **Storage is dict/collection-based, NOT file-path** (`./user` ≠ `user` on seller login).
4. **Duplicate registration = INSERT, not update** (both passwords work after re-register).
5. **Buyer/seller collections are separate** (seller login can't see buyer records and vice versa).
6. **Session user stores raw JSON type** (int/bool/dict/list all preserved in session cookie).
7. **Flask secret NOT in rockyou** (full crack done, flask-unsign, no hit).
8. **Invite code NOT derivable from**: username/password/bio (plain/md5/sha1/sha256 full+trunc), salts (NOSJ/SAFCSP/flagyard/json/invite), REVERSED values (NOSJ = JSON reversed theme!), base64, uuid5, instance ID `k23cb3ed...` (plain/derived/prefixed), session parts (payload/timestamp `appXXXX`/signature/full cookie), self-mass-assigned `invitation` field on buyer, mass-assigned `invitation`/`code`/`invite*` fields on SELLER, common CTF codes (WELCOME/INVITE/2026/123456/firstmanstanding...), field-name variants (invitation/invite/code/token/invitationCode/...), header-based (X-Invitation...), query-param-only.
9. No substring oracle on invite (all 95 printable single chars rejected).
10. No hidden routes in raft-small-words scan (~32k/38k done before death): only `/logout` new. No `/api/*`, no `/static` extras, no source files, no `.git`, no `/console`.
11. No 403-bypass on dashboard (headers, path tricks, method tricks all fail).
12. No vhost/Host-header access to dashboard.
13. schema rejects: strings/nums/lists/dicts/None for `activated`; NaN/Infinity parsed by json.loads but schema-rejected.
14. `/register/seller` parses body manually (any content-type); `/login/*` + `/invite` use Flask `get_json` (415 otherwise) — **parser asymmetry, unexploited so far**.

## Session cookie sample
`eyJyb2xlIjoiYnV5ZXIiLCJ1c2VyIjoibmVndGVzdDEifQ.app4zQ.QBqqeJ31fMqE_MQz0vAIg3fb9Jg`

## Tools/Files
- `Exploit.py` — session forgery + dashboard flag dump (needs SECRET_KEY, usage: `python3 Exploit.py <secret>`)
- Background: `/tmp/opencode/flaskcrack.log` (rockyou, DONE, no hit), `/tmp/opencode/nosj_ffuf.log` (raft-small-words, killed at 32k/38k before writing JSON)

## Remaining Hypotheses
1. Parser differential register/seller (manual json.loads) vs others — e.g., UTF-16/32 BOM auto-detection differences, raw_decode trailing data.
2. Last ~6k entries of raft-small-words ffuf never scanned — rerun on fresh instance.
3. Possible seeded activated seller ("First Man Standing"?) whose username/password unknown.
4. Invite code may be per-instance env (INVITE_CODE) leaked somewhere not yet found.
5. seller dashboard may require existing user re-check; forged session may need real activated username.

## Reproduce Snippets
```bash
# register buyer + login
curl -s -X POST $BASE/register/buyer -H 'Content-Type: application/json' -d '{"username":"u1","password":"p"}'
curl -s -c jar -X POST $BASE/login/buyer -H 'Content-Type: application/json' -d '{"username":"u1","password":"p"}'
# invite test
curl -s -b jar -X POST $BASE/buyer/invite -H 'Content-Type: application/json' -d '{"invitation":"x"}'
# register seller
curl -s -X POST $BASE/register/seller -H 'Content-Type: application/json' -d '{"username":"s1","password":"p","bio":"b","activated":false}'
```
