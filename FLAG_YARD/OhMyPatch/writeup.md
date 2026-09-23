# OhMyPatch

## Flag
`FlagY{e01345a53020309f4424edbeadb4632a}`  (verified live)

## Category
Web (FlagYard) — "Butcher" portal

## Summary
The Flask portal exposes `PATCH /patch`, which applies an **RFC 6902 JSON
Patch** document to the in-memory user store **with no authorization check**.
A registered user indexes themselves in the `/users` list (list index, NOT the
JWT `sub` id) and replaces their own `role` with `admin`. Because the patch is
persisted, the subsequent `GET /flag` request — gated only on `role == admin` —
returns the flag.

## Steps
1. Register a user; the API reveals required fields one at a time
   (`Missing field: name`, `age`, `department`). Provide
   `{username,password,name,age,department}` -> returns a flask-jwt-extended
   access token.
2. `GET /users` returns `{role, users:[...]}`. Map your user (id from JWT `sub`)
   to its **list index** (index ≠ id; e.g. id 5 -> index 4).
3. Escalate to admin via `PATCH /patch`:
   ```json
   PATCH /patch   Authorization: Bearer <token>
   [{"op":"replace","path":"/users/4/role","value":"admin"}]
   ```
   Returns the patched store with `role:"admin"` — and it persists (visible on
   a fresh `GET /users`).
4. `GET /flag` -> `{"flag":"FlagY{...}"}`.

## Key findings
- `GET /users`, `GET /flag`,`POST /register` require a Bearer token.
- `/patch` is 405 for everything except **PATCH**.
- The patch JSON must be an RFC 6902 list of `{op,path,value}`; a bare object
  yields `Invalid JSON data`.
- Missing authorization on the patch endpoint = the bug (an authenticated user
  can promote themselves); the JSON-pointer path is list-index based (IDOR).

## Reproduce
```bash
python3 solve.py <target-url>
```

## Flag
`FlagY{e01345a53020309f4424edbeadb4632a}`