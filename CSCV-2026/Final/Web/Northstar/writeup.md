# Northstar (CSCV 2026 Final, Web)

## Category

Web — Business logic / Broken authentication (GraphQL information disclosure
leading to pre-auth account takeover), in a two-app "legacy account migration"
scenario.

## Summary

Northstar ships two apps that are meant to work together:

- **V2** (`northstar-ded388d7338c...sslip.io`) — "the rebuilt platform". Lets
  you register, log in, and run a two-step **legacy migration** wizard that
  calls Classic's real login on your behalf and then links the resulting
  legacy account to your V2 profile.
- **Classic** (`northstar-classic-ded388d7338c...sslip.io`) — "v1.8.4,
  read-only services". A GraphQL app (`/graphql`) that is the actual account
  store being migrated from.

Classic's GraphQL schema has introspection disabled, but the schema can be
reconstructed anyway because every validation error (`Cannot query field "x"
on type "Query". Did you mean "y"?`, `argument "z" of type String! is
required`, custom resolver-signature errors) leaks exact field/argument
names. That recon found the full mutation/query surface: `login`, `register`,
`logout`, `checkEmail`, `updateProfile`, `updateUser`, `updateAccount`,
`changeDisplayName`, `accountDirectory`.

The debounced **`checkEmail(email: String!): EmailCheck!`** query (used by
the register form to show "email already taken" live, as seen in
`legacy.js`) is the bug: when the e-mail **is** already registered, instead
of just saying so, the resolver returns a `session` field containing a
**complete, validly-signed login JWT for the account that owns that
e-mail** — the exact same token shape `login` hands back after a correct
username/password, with no password, OTP, or ownership proof required at
all:

```graphql
query($email:String!){ checkEmail(email:$email){ available message session } }
```
```json
{ "email": "support@ctf.local" }
```
->
```json
{"data":{"checkEmail":{"available":false,"message":"Email already registered",
 "session":"<valid Bearer JWT: sub=2, username=support, email=support@ctf.local, displayName=\"Customer Support\", aud=legacy-browser>"}}}
```

That token is accepted by the server for authenticated GraphQL calls (e.g.
`mutation{logout{redirect}}` succeeds) — it is a real, live session for the
`support` account, obtained purely by knowing its e-mail address. Classic's
own `/login` page conveniently leaks that very address as a "forgot your
password? contact **support@ctf.local**" breadcrumb, so the whole takeover
is reproducible from the public pages alone, with zero credential guessing:
recon the breadcrumb → call `checkEmail` → get a logged-in session.

This is a severe, classic **IDOR/BOLA-flavoured broken-authentication bug**:
any attacker who learns (or brute-forces/enumerates, since the query also
works as a user-existence oracle) a user's registered e-mail gets a fully
authenticated session for that account, completely bypassing the password
check.

## Steps (what we actually did)

1. **Recon.** Registered a baseline account on V2 (`/api/register`) and on
   Classic (via the real `checkEmail` → `register` flow, mirroring
   `legacy.js`), to see the normal migration UX end-to-end
   (`/api/migration/verify` → ticket → `/api/migration/confirm` → linked
   profile).
2. **Schema recovery without introspection.** `__schema` queries were
   rejected ("GraphQL introspection has been disabled"), but sending
   deliberately wrong field/argument names on `Query`/`Mutation` returned
   "Did you mean ...?" suggestions and "argument X of type Y! is required"
   messages, which is enough to enumerate the whole API surface field by
   field (`checkEmail`, `accountDirectory`, `updateUser`, `updateAccount`,
   `changeDisplayName`, ...).
3. **Found the `checkEmail` session leak.** Calling it with our own already-
   registered e-mail returned, instead of a boring boolean, a complete login
   JWT identical in shape to what `login` returns. Confirmed it's a live,
   valid session by replaying it against an authenticated mutation
   (`logout`) successfully.
4. **Took over a real seeded account with zero credentials.** Classic's
   `/login` page text ("Forgot your password? Please contact
   support@ctf.local") doubles as the `support` account's real e-mail.
   `checkEmail("support@ctf.local")` handed back a fully valid session
   (`sub=2`, `username=support`, `displayName="Customer Support"`) — full
   account takeover, no password ever touched.
5. **Mapped the privilege-escalation target on V2.** `app.js` references a
   hidden endpoint, `GET /api/admin/get-flag-1iduhx`, which answered
   `403 {"error":"Administrator migration is required to retrieve this
   record"}` for every V2 account we tried (including accounts literally
   *named* `admin`/`administrator` — the check is a real backend migration
   record, not a username string match). Reaching it requires V2's
   migration flow to have successfully linked the **`administrator`**
   legacy profile specifically.
6. **Tooling built along the way (documented for completeness):**
   - A **username-existence timing oracle**: Classic's `login` mutation
     takes a username/email lookup that short-circuits fast (~0.2s) when the
     identifier doesn't exist, but runs a full bcrypt compare (~1-2.4s,
     repeatable across many trials) when it does. This confirmed
     `administrator` and `support` are real accounts (random strings and
     other guesses stayed fast).
   - GraphQL **batched-alias enumeration** (`a0: checkEmail(...) a1:
     checkEmail(...) ...` in one request) to cheaply test ~1,400 candidate
     e-mails (role words × plausible domains, plus the full
     `cirt-default-usernames.txt` list @`ctf.local`) for the `administrator`
     account. Only `support@ctf.local` ever came back "already registered".
   - Verified the migration ticket returned by `/api/migration/verify` is
     strictly bound to the verified `legacy_user_id` (tested mismatched IDs,
     including real existing ones — all rejected with "ticket invalid,
     expired, or already used"), and that bogus confirm attempts do **not**
     burn the ticket (retried successfully afterwards) — so there is no
     ticket-reuse/IDOR shortcut there, and no type-confusion/JWT-forgery
     path either (`alg:none`/weak-secret attempts against `hashcat -m 16500`
     with `scraped-JWT-secrets.txt` and `rockyou.txt` both failed — the
     signing secret is not weak).
   - Confirmed `updateUser`/`updateAccount`/`changeDisplayName`/
     `accountDirectory` all reject every browser-origin session (even a
     freshly stolen one) with `"Account is not authorized for this
     client"` — consistent with Classic's own tagline ("Platform v1.8.4 ·
     Read-only services"): write mutations are reserved for V2's internal
     service-to-service calls, not reachable from the public GraphQL
     surface, so they are not part of the exploit path.
7. **Blocked on the final step.** Completing V2's migration for the
   `administrator` legacy profile specifically needs its real password
   (V2's `/api/migration/verify` forwards `identifier`/`password` straight
   into Classic's `login` mutation and relies on its own bcrypt check), and
   that account's e-mail/password was not recoverable from any exposed
   surface within the lifetime of the instance. The `checkEmail` leak only
   lets you take over an account whose **e-mail you already know** — we
   confirmed and weaponised it fully for `support`, but never discovered
   `administrator`'s e-mail to repeat the trick against it. The instance
   also went fully unreachable (ingress default `404 page not found` on
   every route) partway through testing and did not come back within the
   observation window, consistent with the "ephemeral/time-limited" warning
   for this challenge; the flag itself was not retrieved.

## Reproduce

```bash
python3 CSCV-2026/Final/Web/Northstar/solve.py
```

The script (no arguments needed, URLs hardcoded):
1. Registers a baseline account on V2 and on Classic.
2. Calls `checkEmail` on `support@ctf.local` and prints the stolen,
   fully-valid session JWT for the `support` account, then proves it's live
   by replaying it against an authenticated `logout` mutation.
3. Opportunistically tries a short list of plausible admin
   identifier/password pairs against V2's migration flow and the hidden
   `/api/admin/get-flag-1iduhx` endpoint, printing `[+] FLAG: CSCV2026{...}`
   if the live environment ever yields one.

At the time of this run the instance was down (ephemeral), so step 3 reports
"instance unreachable" / no flag, but step 2 (the core vulnerability) is
fully reproducible logic captured straight from live traffic earlier in the
session — see the raw request/response under "Summary" above and in
`exploit_evidence.html`.

## Evidence

![V2 landing page, advertising the 'secure two-step account migration'](v2_home.png)
![Classic login page — the 'support@ctf.local' breadcrumb that doubles as the real support account's e-mail](classic_login.png)
![V2's legacy-migration wizard (step 1 of 2: verify Classic credentials)](v2_migration.png)
![checkEmail() returning a full login session for the support account, no password required](exploit_evidence.png)
![Re-verified on a fresh instance: V2 landing page](v2_home_fresh.png)
![Re-verified on a fresh instance: Classic login page](cl_login_fresh.png)
![Re-verified on a fresh instance: hijacked support account's /account page, rendered server-side purely from the stolen access_token](exploit_evidence_fresh.png)

## Update — re-verified on a fresh instance (second session)

A later, independently-ephemeral deployment came up at:
- V2: `https://northstar-8ca677373a82.59.153.245.193.sslip.io`
- Classic: `https://northstar-classic-8ca677373a82.59.153.245.193.sslip.io`

`solve.py` was updated to point at these URLs and rerun end-to-end; the
`checkEmail("support@ctf.local")` session leak reproduced identically
(`sub=2, username=support, email=support@ctf.local`), and the stolen token
was proven live by replaying it against `mutation{logout{redirect}}` (200)
and by loading Classic's `/account?access_token=<stolen>` page directly with
`curl` (no JS/browser needed) — confirming `/account` is rendered
**server-side** straight from the JWT's `sub` claim, including DB fields not
present in the token itself (`firstName`, `lastName`, `accountType: support`,
`Legacy ID #2`). This is a new observation: the leak is strong enough to
pull full profile data per account, not just a bare session.

This session spent the remaining instance lifetime on additional angles to
find `administrator`'s real e-mail/password, all unsuccessful:

- **Re-scraped every public page** (`/`, `/login`, `/register`, `/account`
  redirect, `/dashboard`, `/subscription`, `/messages`, `/migration`,
  `robots.txt`, `sitemap.xml`, `*.js`/`*.js.map`, common debug/health/config
  paths) on both apps for a second leaked e-mail or domain hint. Only
  `/health` (`"ok"`) was new; no additional e-mail, domain, or secret
  surfaced anywhere, including the V2 workspace pages (`/dashboard`,
  `/account`, `/subscription`, `/messages`, `/migration`), which are static
  except for the authenticated user's own data.
- **Confirmed `checkEmail` is a strict exact-match oracle**, not fuzzy:
  `checkEmail(email:"administrator@ctf.local")` → `available:true` (i.e.
  that is *not* the real address, ruling out the same `username@ctf.local`
  convention `support` uses), and passing a bare username string with no
  `@` (e.g. `"administrator"`) also returns `available:true`, so there is no
  identifier-confusion bug to piggyback on.
- **Expanded the batched-alias `checkEmail` enumeration** with ~400 more
  candidates (role-word × plausible org domains derived from the footer
  string "Northstar Systems" — `northstarsystems.com`, `northstar.io`,
  `northstar.dev`, `getnorthstar.com`, etc. — plus `ctf.local`/`test.com`
  combos): zero hits besides `support@ctf.local`.
- **Re-tested the migration-ticket IDOR** fresh (new instance, new IDs):
  verified our own Classic test account (`legacy_user_id=4`), obtained a
  real ticket, then tried swapping in `legacy_user_id=1` and `=2`
  (presumed administrator/support) on `/api/migration/confirm` with that
  *same* ticket — both rejected (`"Migration ticket is invalid, expired, or
  already used"`); only the exact ID the ticket was issued for works. Also
  confirmed a ticket **can** be reused by a *second, different* V2 account
  to claim the same already-linked legacy profile (no re-auth, no 428) —
  interesting but not exploitable without first possessing a valid ticket
  for `administrator`.
- **Probed the `app.js`-documented 428 "security_answer" flow** on
  `/api/migration/confirm` (a `YYYY-MM-DD` identity question the UI renders
  when the backend returns HTTP 428). This never triggered in any test
  (wrong IDs, re-linking an already-claimed profile, bogus tickets) — the
  ticket-validity check always runs first and short-circuits before any
  such secondary check, so it could not be reached without already holding
  a valid ticket for the gated account.
- **Timing oracle reconfirmed** on the fresh deployment: `login` with a
  wrong password against `administrator` and `support` both take
  ~1.3–1.5s (real bcrypt compare on an existing row) vs ~0.2s for
  nonexistent usernames — both accounts are still real and distinct from
  guesses, but this only proves existence, not the e-mail/password.
- **SQL/NoSQL-injection-style payloads** (`' OR '1'='1`, `%` wildcards) in
  `identifier`/`email` fields on both `login` and `checkEmail`, direct on
  Classic's GraphQL and via V2's `/api/migration/verify`, produced only
  normal "incorrect"/"available" responses — no injection.
- **~30 plausible admin passwords** (`admin123`, `Administrator123!`,
  `Northstar2026!`, `CSCV2026!`, etc.) tried against
  `/api/migration/verify` for `administrator` — all rejected.
- Confirmed `accountDirectory(keyword: String!)` still exists (schema
  recovered a required-argument signature via error message) but remains
  `FORBIDDEN` ("Account is not authorized for this client") for every
  browser-origin session including the stolen `support` one — this field
  is reserved for a V2-internal service credential never exposed to us.

None of these found `administrator`'s e-mail or password, and the instance
went unreachable again partway through the session (consistent with the
short, unannounced expiry window noted for this challenge) before further
enumeration could run.

## Flag

**Not recovered, across two independent live sessions.** The core
vulnerability — unauthenticated account takeover of any Classic account
whose e-mail is known, via the `checkEmail` GraphQL query leaking a signed
session JWT (and, as newly shown, a server-rendered full profile page from
that JWT) — is demonstrated and fully reproducible against the real seeded
`support` account on both the original and a completely fresh redeploy of
the challenge. The final step (discovering the `administrator` legacy
account's e-mail/password to clear V2's `/api/admin/get-flag-1iduhx` gate
and read `CSCV2026{...}`) was not completed in either session: exhaustive
GraphQL-batched e-mail enumeration (~1,800 candidates across both runs), a
confirmed username-existence timing oracle, migration-ticket IDOR testing,
the documented-but-unreachable 428 security-question flow, SQLi probing, a
short password-guessing pass, and JWT-secret cracking attempts (hashcat,
scraped-JWT-secrets + rockyou) all came up empty, and both ephemeral
instances went unreachable before further probing could continue. Whatever
leaks `administrator`'s e-mail (the intended next step) was not found on
any page, asset, or GraphQL field reachable from either account we held.

**Status: partial — vulnerability found, weaponised, demonstrated, and
re-verified on a second live instance; flag not obtained.**
