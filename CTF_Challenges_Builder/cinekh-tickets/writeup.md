# CineKH Tickets

## Category
Web (JWT / algorithm confusion)

## Summary
The app uses a Keycloak-style IdP that signs access tokens with RS256 and exposes
the realm's public key at the standard JWKS endpoint
(`/realms/cinekh/protocol/openid-connect/certs`). The VIP screening endpoint
requires `role: vip` or `admin`, but the token verifier
(`app/auth.py:verify_token`) accepts **both** RS256 and HS256 — and the HS256
branch uses the realm's **public key PEM string** as the HMAC secret. Since that
key is public by design, anyone can forge an HS256 token with `role: vip` that
the verifier accepts as legitimately issued ("RS256 → HS256 key confusion").

## Steps
1. Log in as the demo user (`moviefan:popcorn123`) via `POST /api/login` to get a
   legitimate RS256 token and see the expected claims.
2. Fetch the JWKS from `/realms/cinekh/protocol/openid-connect/certs` and rebuild
   the public key PEM deterministically from the RSA `n`/`e` components.
3. Forge a new JWT: same claims but `"role": "vip"`, header `alg: HS256`, signed
   with HMAC-SHA256 using the PEM string as the secret (done by hand — modern
   PyJWT refuses PEM-shaped HMAC keys precisely to block this attack).
4. `GET /api/vip-screening` with `Authorization: Bearer <forged>` returns the flag.

## Reproduce
```bash
python3 CTF_Challenges_Builder/cinekh-tickets/solver/solve.py https://cb53-103-244-249-12.ngrok-free.app
```

## Flag
KTORM{K3YCL0ACK_CAnN0OT_0PeN_Y4OR_Hea$T}
