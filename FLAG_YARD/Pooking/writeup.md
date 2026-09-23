# Pooking — FLAG_YARD / WEB

## Category
Web (Node/Express + MongoDB/Mongoose car-rental app)

## Summary
The authentication-recovery flow passes caller-supplied JSON straight into Mongoose
queries, so NoSQL operator objects become query operators. Three sinks chain into
full account takeover of any user, including the seeded `senior_admin`:

1. `POST /api/forgot-password {"email":{"$regex":"^x"}}` → mints a reset token for the
   **first** user whose email matches. `200 "link sent"` = ≥1 match, 404 = none →
   a user-existence oracle.
2. `POST /api/reset-password {"email":{"$regex":"^x"},"token":{"$ne":""},"newPassword":"…"}`
   → the token comparison is operator-injectable, so the password can be reset
   without ever knowing the token.
3. `POST /api/login {"email":{"$regex":"^x"},"password":"<new pw>"}` → same operator
   selection + fresh bcrypt match → login. The login response returns the **entire
   user document**, which for the admin includes `role:"senior_admin"` and the
   `flag` field.

Regex filtering also turns the oracle into a full email enumeration primitive
(trie-walk with character-class bisection).

Secondary findings:
* `GET /api/cars?category[$ne]=Economy` — the whitelisted car filters (category,
  make, maxPrice) also take raw operator objects. `$where` is rejected by mongod.
* `/api/login` leaks the bcrypt hash of every account you can authenticate as.
* `/api/register` ignores `role`/`isAdmin` (real fields: fullName, email, phone,
  password); `isActive:true` is just the model default.
* NoSQLi on `find-booking` / `booking-details` / `/api/bookings` does NOT work
  (params cast, or the urlencoded parser is `extended:false` so `x[$ne]=y` stays a
  literal key).

## Steps
1. Enumerate users: walk the email space with the forgot-password oracle
   (`^prefix` extends, `^prefix@` marks end of the local part, character-class
   bisection per node). Found `4dm1n15tr4t0r@…`.
2. Walk the domain after the `@` → `4dm1n15tr4t0r@p00k1ng.fl4gy4rd.com`.
3. `forgot-password` on that exact email → `reset-password` with
   `{"token":{"$ne":""}}` → `login` with the new password.
4. The login response contains `"flag":"FlagY{00aedc79a867c4e70ffff7686f4d193e}"`
   (plus `role: senior_admin`, `department: IT Security`, `accessLevel: Level 5`).

## Reproduce
```bash
python3 solve.py http://<instance-host>            # -> [+] FLAG: FlagY{...}
python3 solve.py http://<instance-host> --enumerate  # full user-base walk (slow)
python3 walk2.py http://<instance-host> /tmp/state.json  # raw enumerator
```

## Flag
`FlagY{00aedc79a867c4e70ffff7686f4d193e}` — verified: fresh rerun against the live
instance printed `[+] FLAG: …` (login response of the admin account,
`_id 6aa250e6a3a2a684c8219c83`). Evidence in `proof.txt`.

## Notes
* FlagYard instances are disposable (~20–45 min) and re-seed the DB: registered
  accounts and reset passwords vanish on redeploy, but the seeded admin (and its
  flag) is regenerated identically. Re-run `solve.py` on each new URL.
* Throughput: the oracle sustains ~40–90 probes/s; a naive char-by-char trie walk
  is ~40 probes/node, the character-class bisection ~10 — use bisection.
* Watch for transient DNS failures when probing in parallel; retry rather than
  concluding "not found".
* No prompt-injection content found in any challenge output.
