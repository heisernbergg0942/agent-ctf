---
name: ctf-nosql-injection-mass-assignment
description: Use when a login accepts NoSQL operator objects.
---
# NoSQL Auth Bypass + Mass-Assignment

Proven on: CNCC NOSQL-INjection (FirstRound), FlagYard NOSJ.

## Auth bypass with operator objects
When a JSON login builds a query from the submitted object instead of casting
values to scalars, `$`-operator objects match and bypass passwords:

```json
{"username": {"$ne": null}, "password": {"$ne": null}}
```
To land on a specific hidden/system account (exclude known users):
```json
{"username": {"$nin": ["janedoe", "notadmin"]}, "password": {"$ne": null}}
```

## Mass assignment on profile/update
After auth, the profile/update endpoint may blindly merge any submitted fields
into the record. Rename the hidden admin so the admin-list redaction no longer
hides it, then log back in with the operator object and read the `flag` field:
```json
{"username": "visiblehuh", "isAdmin": true, "status": "active"}
```

## When to suspect it
- Error logic leaks that a user EXISTS vs wrong creds (existence oracle).
- Profile/update returns 200 and persists extra keys.
- Prompt jokes about SQL but stores differently (note app = Mongo).

## Pitfall
- jsonschema-strict endpoints cast types and reject operators -> this does not
  apply; try the surrogate-key skill instead.
