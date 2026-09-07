# Organizer Writeup — KTORM SLA Café

## Summary

Three chained authentication factors, each with a distinct, intentional
flaw, gate a manager-only `/flag`. Balance: ~50% crypto (hash
recognition/cracking, HMAC oracle brute force), ~40% web (session/state
handling, WebAuthn protocol abuse), ~10% information gathering (finding
the leaked hash, the debug JS bundle, and the relevant endpoints among
decoys).

Flag: `KTORM{ICE_AMeREcano_Sugar70%_4$FOR_y0U}`

## Stage 1 — Something You Know

**Flaw:** the server pre-computes and ships `SHA256(password)` to the
client in `APP_CONFIG.pwHash` on `/login` (see `app/templates/login.html`
and `app/routes.py::login_page`), ostensibly so the client could
"short-circuit obviously wrong passwords" — a plausible-sounding but
insecure feature.

**Solve path:**
1. View source on `/login`, find `pwHash` (a 64-hex-char string → SHA-256
   by inspection).
2. Crack it via CrackStation or an offline wordlist containing
   `northpole123`. It's deliberately weak/common so this is fast.
3. `POST /api/login {"username": "barista", "password": "northpole123"}`.
4. Server advances `SessionState.stage` to `STAGE_LOGGED_IN` (1), keyed
   by the session id embedded in the signed cookie
   (`app/state.py::SessionState`, `app/security.py`). The cookie itself
   never carries the stage — only a signed opaque session id — so
   editing the cookie's plaintext accomplishes nothing.

## Stage 2 — Something You Have

**Flaw:** the app implements a real SHA-256 HMAC-based TOTP
(`app/totp_util.py`, `pyotp.TOTP(..., digest=hashlib.sha256)`) with a
secret nobody is meant to learn directly. But a "debug oracle" —
`POST /api/something-you-have-verify?debug=1` — leaks
`HMAC-SHA256(ORACLE_KEY, current_code)` on every failed attempt.
`ORACLE_KEY` itself is shipped in `/static/js/oracle-debug.js`, a "left
in by mistake" maintenance bundle.

Because `ORACLE_KEY` is known and there are only 10^6 possible 6-digit
codes, a player can locally compute `HMAC-SHA256(ORACLE_KEY, candidate)`
for every candidate and find the one matching the leaked digest — this
recovers the *current* code without ever learning the TOTP secret,
comfortably inside the 30-second window (well under a second in
practice; see the browser-console timing in `tests/test_e2e_full_chain.py`
and `solver/solve_stage1_stage2.py`).

**Solve path:**
1. Fetch `/static/js/oracle-debug.js`, extract `ORACLE_KEY`.
2. `POST /api/something-you-have-verify?debug=1 {"code": "000000"}`
   (or any wrong guess) → response includes a `debug` envelope; the real
   field is `hmac_leak` (a 64-hex-char SHA-256-shaped HMAC), mixed in
   among decoy fields (`trace_id`, `node`, `build`, `cache_hit` —
   regenerated per boot in `app/decoys.py`).
3. Brute force all 1,000,000 six-digit strings against that HMAC.
4. `POST /api/something-you-have-verify {"code": "<recovered>"}` (no
   `?debug=1` needed) → `STAGE_TOTP_OK` (2).

**Why the debug-vs-normal split matters:** the *normal* path (no
`?debug=1`) never leaks anything, so a player who never finds the debug
bundle is stuck brute-forcing against the live rate limit of one guess
per legitimate request — infeasible in 30 seconds. The debug leak is the
entire intended path.

## Stage 3 — Something You Are (WebAuthn identity confusion)

This is the core of the challenge. **All WebAuthn cryptography is real**
— `app/webauthn_util.py` wraps `python-fido2`'s `Fido2Server`, which
performs genuine ES256 signature verification, challenge/origin/RP ID
checks, and authenticator data parsing per spec. Nothing about the
crypto is weakened or mocked.

**Flaw:** in `app/routes.py::webauthn_auth_verify`, after
`webauthn_util.authenticate_complete()` returns a *correctly verified*
matching credential (proving the caller holds a genuine, previously
registered private key and produced a valid signature over the current
challenge/origin/RP ID), the handler decides **whose account to log the
session in as** using `response.response.user_handle` — a field
supplied by the client inside the assertion response JSON, and *not*
covered by the authenticator's signature (the signature covers
`authenticatorData || SHA256(clientDataJSON)`; `userHandle` rides
alongside it, unsigned, exactly per the WebAuthn spec's
`AuthenticatorAssertionResponse.userHandle`). The correct pattern would
be to look up the credential's bound owner
(`store.get_credential(matched.credential_id).owner_username`) and
ignore the client-submitted handle entirely; this app does look the
credential record up (to reject totally unknown credential IDs) but then
discards that owner information for the identity decision.

Because a player can register their own passkey as `barista`
(`user_handle = Base64URL(SHA1("barista"))`, per
`config.webauthn_user_handle`), get a fully legitimate assertion for it,
and then simply edit the JSON body's `userHandle` field before it
reaches the server, they can present a cryptographically valid signature
(theirs) alongside an identity claim (the manager's) that the server
never cross-checks.

**Solve path:**
1. `POST /api/webauthn/register/options` → `navigator.credentials.create()`
   with a real authenticator (or a CDP virtual authenticator for
   scripting) → `POST /api/webauthn/register/verify`. Registers an ES256
   credential bound to `barista`'s derived handle.
2. `POST /api/webauthn/auth/options` → `navigator.credentials.get()` →
   a genuine assertion is produced, including
   `response.userHandle = Base64URL(SHA1("barista"))` by default.
3. **Before** sending it, replace `userHandle` with
   `Base64URL(SHA1("bunchayyy"))` — everything else in the payload
   (`id`, `rawId`, `clientDataJSON`, `authenticatorData`, `signature`)
   is untouched and still verifies correctly, because it's still the
   player's own, real credential and signature.
4. `POST /api/webauthn/auth/verify` → server verifies the signature
   (passes, it's genuine), looks up the credential (found, it's
   registered), and then trusts the tampered `userHandle` →
   `session.stage = STAGE_MANAGER`, `session.username = "bunchayyy"`.
5. `GET /flag` → flag.

See `solver/stage3_browser_exploit.md` for the literal DevTools console
script, and `tests/test_e2e_full_chain.py` for a fully automated version
using Playwright + a CDP virtual WebAuthn authenticator (real key
generation, real signing, no crypto mocked) that asserts the whole chain
end to end, including a correct-signature-but-wrong-identity sanity
check and a tampered-signature rejection check exercised during
development.

## Design notes on fairness / anti-trivial-automation (not "AI-proof")

- **Stage 2's 30-second window and 10^6 keyspace** make an *online*
  brute force against the live endpoint infeasible, forcing the
  intended offline-HMAC-oracle path — this filters out naive
  "just brute force it" scripts without requiring any cleverness beyond
  finding the debug bundle.
- **Stage 3 cannot be solved by a plain HTTP client.** A valid
  `signature` requires an actual ECDSA private key operation performed
  by something implementing the authenticator side of CTAP2/WebAuthn.
  This rules out simple `requests`/`curl` automation entirely — the
  Playwright + CDP virtual-authenticator route in the e2e test is about
  as automated as it gets, and it still has to go through a real browser
  engine's WebAuthn implementation.
- **Session progression is entirely server-side**
  (`app/state.py::SessionState`), keyed off a *signed* opaque cookie
  (`itsdangerous.URLSafeSerializer`). There is no plaintext stage field
  to tamper with — the only way to move a session between stages is to
  actually satisfy each stage's check.
- **WebAuthn challenges are one-time and session-bound**
  (`webauthn_reg_state` / `webauthn_auth_state` on `SessionState`,
  consumed unconditionally — success or failure — the instant a
  verify endpoint is called). A leaked or replayed challenge from a
  previous attempt cannot be reused.
- **Decoys** (`app/decoys.py`): device names on the registration page,
  extra JSON fields on the debug leak, and a couple of flavor routes
  (`/api/menu`, `/kitchen/notes`, `/api/status`) are regenerated at
  every process boot and carry no information relevant to solving any
  stage. They exist to make grep-for-the-interesting-string approaches
  slightly less immediately conclusive, not to gate the solution.
- **Soft automation friction** (`app/botcheck.py`, wired into
  `app/__init__.py`'s `before_request`): a request whose User-Agent looks
  like a default-configured script/bot (`python-requests`, `curl`,
  `HeadlessChrome`, `Selenium`, etc.) or whose browser reports
  `navigator.webdriver === true` (Selenium/Playwright/Puppeteer's
  default, reported via a beacon in `app/templates/base.html`) wipes
  that session's progress back to the start. This is explicitly *not* a
  hard block: both signals are trivially spoofed (a normal `User-Agent`
  header; one line patching `navigator.webdriver`), and
  `solver/solve_stage1_stage2.py` and `tests/test_e2e_full_chain.py`
  both do exactly that, with a comment explaining why. It exists to
  reset naive default-configured scrapers/bots that never adjust, not
  to stop a solver who's paying attention.
- **Per-session request throttle** (`app/ratelimit.py`, wired into
  `app/__init__.py`'s second `before_request`): the `/api/*` surface is
  capped at 30 requests per 10-second sliding window per session id.
  Page routes are never throttled. This is pure resource-exhaustion
  defense, not a puzzle mechanic — the intended solve makes a handful
  of `/api/*` calls total per stage (login once, the debug oracle once
  or twice, four WebAuthn round trips), and the 10^6-candidate TOTP
  brute force happens entirely client-side/offline against the single
  leaked HMAC, never touching this limit. It only bites a retry loop
  that never terminates, or a script that tries to brute force an
  endpoint directly (e.g. guessing TOTP codes one at a time against the
  live endpoint) instead of using the intended oracle.
- None of the above claims the challenge is immune to AI-assisted
  solving — a capable player (human or AI-assisted) reading the source,
  recognizing the SHA-256 hash, understanding HMAC oracles, and
  understanding that WebAuthn's `userHandle` is client-supplied and
  unsigned will solve it quickly. That's the intended skill test, not a
  detection-evasion contest.
