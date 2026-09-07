# KTORM SLA Café — From Barista to Manager

**Category:** Web / Crypto (mixed) &nbsp;|&nbsp; **Difficulty:** Medium-Hard

## Story

You're a barista at **KTORM SLA Café**, tucked at the foot of a sandstone
courtyard modeled on Angkor's gopura gates. The café's employee console
gates manager access — payroll, supplier contracts, and `/flag` — behind
three checks the SLA compliance poster in the break room loves to brag
about:

1. **Something you know** — an employee login.
2. **Something you have** — a rotating six-digit code.
3. **Something you are** — a registered passkey.

Manager **Bunchayyy** is the only account allowed past all three. You're
not. Get in anyway.

## Goal

Retrieve the contents of `/flag`. It is only served to a session that has
reached manager access.

## Where to start

```
GET /            -- landing page
GET /login       -- employee login
```

Everything server-side tracks your progress against a signed, opaque
session cookie — there's no plain progress value in the cookie to edit.
Each check has to be genuinely passed.

## Something You Know

The login page ships more than a form. Something in the page source
already knows what the password looks like, hashed. If you recognize the
hash format, a cracking tool (CrackStation, `hashcat`, or a plain
wordlist) will get you the plaintext quickly — it's not a strong password.

Username is `barista`.

## Something You Have

A six-digit code, rotating every 30 seconds, guards the next page. It's a
real SHA-256-based TOTP — you are not meant to brute force six digits
against the live endpoint one at a time (that's 10^6 requests, and the
code rotates out from under you well before you finish).

Look for a debug JavaScript bundle. It wasn't supposed to ship to
production. What does it let you compute, and about what?

## Something You Are

Passkeys (WebAuthn) are the last gate. Register your own — it binds to
your own identity, not Bunchayyy's, and there is no way to register
*as* Bunchayyy directly.

But registering isn't the finish line. Look closely at what happens
during *authentication*: what does the server check about the signature
you produce, and separately, what does it check about *whose account*
that signature should count for? Those might not be the same set of
checks.

## Endpoints of interest

```
GET  /login
GET  /totp
GET  /passkey/register
GET  /passkey/auth
GET  /manager
GET  /flag

POST /api/login
POST /api/something-you-have-verify        (add ?debug=1 and see what changes)
POST /api/webauthn/register/options
POST /api/webauthn/register/verify
POST /api/webauthn/auth/options
POST /api/webauthn/auth/verify
```

## Notes

- This challenge uses real WebAuthn cryptography end to end (ES256,
  real signature verification, real challenge/origin/RP ID checks). It
  is resistant to trivial automation for that reason — a scripted HTTP
  client alone cannot forge a valid passkey signature. It is **not**
  "AI-proof" in any stronger sense; understanding *why* a check is
  insufficient is still the actual skill being tested, whichever tool
  you use to get there.
- Decoys are everywhere: extra JSON fields, a "recently seen devices"
  list, a few flavor routes (`/api/menu`, `/kitchen/notes`). None of
  them are load-bearing. If a value doesn't clearly connect to one of
  the three checks above, it's noise.
- Every WebAuthn challenge is single-use and expires after one
  verification attempt, success or failure. Get your interception
  script right before you burn your only shot on a given challenge —
  you can always request a fresh one.

Good luck, and mind the coffee.
