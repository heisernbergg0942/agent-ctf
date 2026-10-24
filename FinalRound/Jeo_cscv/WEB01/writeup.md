# Baby SQL1

**Category:** Web
**Status:** probably solved but needs proof (exploit fully built and reproducible; flag not retrieved because the instance's DB backend died during the session)

## Summary

`/query.php` and `/debug.php` are both blocked by an Apache `Require all denied`
rule that matches only the *exact* request path. Both can be reached by adding
any `PATH_INFO` segment (e.g. `/debug.php/x`) — Apache's deny directive stops
matching, but mod_php still resolves and executes the real script. `debug.php`
additionally has a leftover dev backdoor: the literal query string `?debug=true`
makes it `highlight_file(__FILE__)` and dump its own PHP source before running
any other logic — and this works even on the directly-blocked exact path.

The leaked source shows `debug.php` is guarded by a `CUSTOM_SESSION` cookie
checked against a 24-round Feistel-style XOR/HMAC permutation, keyed entirely by
a **hardcoded constant** (`SESSION_SEED = '1a2b3czzPk'`) baked into the very file
that was just leaked. The permutation has no one-way component (pure XOR +
HMAC-derived round masks), so it is trivially invertible: given the target
`SELECT CURRENT_USER` string, we can compute the required output and run the
permutation backwards to derive a cookie that passes `hash_equals()` — full
authentication bypass without ever touching the database ourselves.

The blocker: every code path that actually touches MySQL (both `query.php`
wholesale, and the `current_database_user()` call inside `debug.php`'s
try-block) throws and returns a generic PHP-level 500 `Internal Server Error`,
**regardless of cookie content, format, or validity** — confirmed by sending
garbage, empty, and well-formed-but-wrong cookies and always getting 500, while
DB-independent code (static pages, `debug.php?debug=true`'s source dump) kept
responding normally the whole time. This is consistent with the challenge
instance's MySQL container having already gone down (rCTF instance TTL),
not a bug in the bypass/forgery logic.

## Step-by-step reproduction

1. Confirm the 403 is a literal-path Apache deny, not a WAF:
   ```
   curl -sk https://<host>/debug.php            # -> 403 (stock Apache page)
   curl -sk https://<host>/debug.php/x          # -> 401 "custom session invalid" (PHP ran!)
   ```
2. Leak `debug.php`'s own source via its dev backdoor:
   ```
   curl -sk "https://<host>/debug.php?debug=true"
   ```
   This reveals `SESSION_SEED`, `PERMUTATION_ROUNDS`, and the full
   `forward_permutation` / `session_target` / `valid_custom_session` logic
   (see `solve.py` docstring for the annotated algorithm).
3. Implement the inverse of `forward_permutation` (pure XOR Feistel network —
   trivially reversible round-by-round) in Python; see `solve.py`.
4. For a candidate `CURRENT_USER` string (e.g. `app@%`), compute
   `session_target(user)`, invert the permutation to get the raw 16-byte
   token, hex-encode it (32 hex chars) and send it as the `CUSTOM_SESSION`
   cookie to `/debug.php/x` (PATH_INFO bypass, no `?debug=true` this time so
   the real auth-gated code runs).
5. If `CURRENT_USER` is guessed correctly, `debug.php` responds `200` with
   `Content-Type: text/plain` and body `required_env('FLAG')` — i.e. the flag.

## Flag

Not retrieved — see Blockers.

## Blockers

- `query.php` is reachable via the same `PATH_INFO` 403 bypass used on
  `debug.php`, but every variant tried (bare, with `?debug=true`, with common
  SQLi param names `id`/`invoice_id`/`search`/`q`, with/without a
  `CUSTOM_SESSION` cookie) returns a flat `500 Internal Server Error`
  consistently, with no variation in response based on payload — strongly
  indicating an uncaught `PDO`/MySQL connection exception on every request,
  i.e. **the database backend is unreachable for this instance**, not a code
  path we failed to find.
- Same signature on `debug.php`'s auth-gated branch: once *any* string-typed
  `CUSTOM_SESSION` cookie is present, the code calls
  `current_database_user(database_connection())` before ever checking token
  validity — and this call throws for every cookie value tested (verified with
  malformed hex, empty string, all-zero hex, and real forged tokens for ~17
  guessed `CURRENT_USER` values), landing in the generic `catch (Throwable)` ->
  500 branch instead of ever reaching `deny_request()`'s 401 or the flag echo.
- We could not independently confirm the exact MySQL `CURRENT_USER` string
  (needed to forge a correct cookie) because the one endpoint that would leak
  it (`query.php`'s invoice-search SQLi) is itself DB-dependent and 500s for
  the same reason.
- `index.php` and `debug.php?debug=true` (both DB-independent) kept responding
  `200` throughout the entire session, ruling out a general network/instance
  outage — this is specifically the MySQL container being down/unreachable
  from the PHP app.

**For a fresh/live instance:** re-run `solve.py` directly — the 403 bypass and
cookie-forgery logic are complete and automated. If the default guess list
doesn't match, extend it, or first recover the live `SELECT CURRENT_USER`
string via the (now presumably working) `query.php` SQLi, then call
`forge_cookie(that_string)` and retry.

## Tools used

curl (manual probing of every 403-bypass + PATH_INFO variant), nmap
(`-p- -T4 --min-rate 2000`, found only 22/80/443 plus a few unrelated
open-but-unrelated ports — no hidden port for the app), Python (Feistel
inversion + forgery automation in `solve.py`).
