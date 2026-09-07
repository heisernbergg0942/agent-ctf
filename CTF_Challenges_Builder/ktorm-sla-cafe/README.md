# KTORM SLA Café — Deployer README

Self-contained Flask CTF challenge. Three chained web/crypto stages
(password hash cracking → HMAC oracle brute force → WebAuthn identity
confusion) gate a manager-only `/flag`.

## Quick start

```bash
cp .env.example .env
# edit .env: set FLAG, and RP_ID/ORIGIN to match how players will reach the box
docker compose up --build
```

The app listens on `:5000` (see `docker-compose.yml` to change the
published port).

## Configuration (`.env`)

| Variable         | Purpose                                                                 | Default |
|-------------------|--------------------------------------------------------------------------|---------|
| `FLAG`            | Returned by `GET /flag` once a session reaches manager stage.            | `KTORM{ICE_AMeREcano_Sugar70%_4$FOR_y0U}` |
| `RP_ID`            | WebAuthn Relying Party ID. Must be a domain/hostname the players' browser actually navigates to (`localhost`, or your real hostname). | `localhost` |
| `ORIGIN`           | Full origin (`scheme://host[:port]`) players use. Must match `RP_ID`'s host. | `http://localhost:5000` |
| `APP_SECRET_KEY`   | Cookie-signing secret. Optional — a random one is generated at boot if unset. | *(random)* |

### Important: `RP_ID` / `ORIGIN` in real deployments

WebAuthn binds credentials to the exact origin used at registration time.
If you're running this behind a reverse proxy / custom domain (e.g. for a
CTF platform that proxies challenges under a subdomain), you **must** set
`RP_ID` to that subdomain's hostname and `ORIGIN` to the full HTTPS origin
players will see in their address bar, or passkey registration/auth will
fail with an origin mismatch. `http://localhost` (any port) is treated as
a secure context by all major browsers, so local testing needs no TLS.

## Why a single worker

Challenge progression, WebAuthn challenges, and registered credentials
live in an in-process Python dict (`app/state.py`), not a database or
shared cache. The `Dockerfile` runs Gunicorn with `-w 1 --threads 8` on
purpose — scaling to multiple worker *processes* would split that state
and randomly break players mid-flow. If you need to scale horizontally,
swap `app/state.py`'s `Store` for a Redis-backed implementation first.

## Resetting state

Restarting the container clears all sessions, credentials, and pending
challenges (everything is in memory). This is expected between rounds or
if a player's console gets into a bad state.

## Solving / verifying the deploy

```bash
cd solver
python3 -m venv venv && source venv/bin/activate
pip install requests
python3 solve_stage1_stage2.py http://localhost:5000
```

That gets you through Stages 1–2 and prints a session cookie. Stage 3
needs a real browser (WebAuthn requires an actual authenticator) — see
`solver/stage3_browser_exploit.md`, or run the fully automated version:

```bash
pip install playwright fido2 flask itsdangerous pyotp cryptography requests werkzeug
playwright install chromium
python3 tests/test_e2e_full_chain.py
```

This spins up the app in-process, drives a headless Chromium with a CDP
virtual WebAuthn authenticator (a real ES256 keypair, real signatures),
exploits the `userHandle` confusion, and asserts `/flag` comes back
correct. Use it as your deploy smoke test — if it passes, the challenge
is solvable exactly as intended.

## Fairness / reproducibility notes

- The password hash, `ORACLE_KEY`, and the userHandle-binding gap are
  fixed and intentional — every deployment is solvable the same way.
- The TOTP secret and cookie-signing secret are randomized per process
  start; neither is meant to be learned directly by players (the
  intended Stage 2 path goes through the HMAC oracle, not the secret).
- Decoy device names, debug metadata fields, and a few flavor routes are
  regenerated at each boot (`app/decoys.py`) so the noise isn't
  memorizable across restarts, without affecting solvability.
