# Hints — progressive

Use these in order. Each one gives away more than the last.

---

### Hint 1 — general

View the page source of `/login`. There's a JavaScript object on the
page beyond what the visible form needs.

<details><summary>Hint 2</summary>

The `pwHash` field is a hex string, 64 characters long. That length and
character set is a signature — it's SHA-256. Paste it into CrackStation,
or hash candidate passwords yourself and compare.

</details>

<details><summary>Hint 3</summary>

The password isn't in `rockyou.txt`'s first thousand lines by luck of
alphabetical order, but it *is* a common, short, dictionary-adjacent
string. Try obvious "seasonal" passwords.

</details>

---

### Hint 4 — general

The page mentions a debug JS file. Fetch it directly — don't rely on it
being linked visibly.

<details><summary>Hint 5</summary>

`POST /api/something-you-have-verify?debug=1` with any wrong code. Look
at what comes back beyond the error message. One of the extra fields is
a 64-character hex string — same length/shape as a SHA-256 digest.

</details>

<details><summary>Hint 6</summary>

That field is `HMAC-SHA256(ORACLE_KEY, current_code)`, not the code
itself. You have `ORACLE_KEY` from the debug JS file. There are only
1,000,000 possible six-digit codes — compute the HMAC of each and find
the one that matches the leaked value. Do this in your browser console
or a script using `hmac`/`crypto.subtle` so it finishes well inside the
30-second window, then submit the winning code to the *same* endpoint
without `?debug=1`.

</details>

---

### Hint 7 — general

Register a passkey first (it's yours, tied to `barista` — that's
expected and fine). Then look at the *authentication* flow separately.
What two different things does a WebAuthn assertion prove: (a) that you
hold a specific, previously-registered credential, and (b) whose account
that credential is supposed to unlock? Are both of those checked with
equal rigor here?

<details><summary>Hint 8</summary>

`response.userHandle` in a WebAuthn assertion is sent by the *client*
(your browser), not signed by the authenticator's private key the way
`authenticatorData` and `signature` are. A server that verifies the
signature correctly but then trusts the client-supplied `userHandle` to
decide *whose* session to grant has a gap between "this credential is
genuine" and "this credential belongs to the account I'm about to log
you in as."

</details>

<details><summary>Hint 9 — the exploit</summary>

1. Register your own passkey as `barista`.
2. On `/passkey/auth`, intercept the assertion in DevTools before it's
   sent (see `solver/stage3_browser_exploit.md` for the exact snippet).
3. Everything about the assertion — challenge, origin, RP ID, signature
   — stays valid for *your own* credential. Only replace
   `response.userHandle` with `Base64URL(SHA1("bunchayyy"))`.
4. Submit to `POST /api/webauthn/auth/verify`. You should get back
   `{"identity": "bunchayyy", ...}`.
5. `GET /flag`.

</details>
