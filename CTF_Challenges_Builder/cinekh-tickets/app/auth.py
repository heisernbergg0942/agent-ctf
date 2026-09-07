"""Token issuance and verification for the CineKH ticket app.

CineKH authenticates through a Keycloak-style realm ("cinekh") that signs
access tokens with RS256 and exposes the realm's public signing key at the
usual `/realms/<realm>/protocol/openid-connect/certs` JWKS endpoint --
exactly like a real Keycloak deployment.

The bug: verify_token() accepts BOTH RS256 and HS256. RS256 verification
is delegated to PyJWT (correct: checks a real signature made with the
private key). HS256 verification is hand-rolled -- using the SAME PEM
string (the realm's PUBLIC key) as the HMAC secret. Since that key is
meant to be public (served unauthenticated over HTTP, by design), anyone
can use it to sign their own HS256 token that this verifier will accept
as if the realm had issued it. This is a real, well-documented class of
JWT vulnerability ("RS256 to HS256 key confusion").

(The HS256 branch is deliberately hand-rolled rather than routed through
PyJWT's own HS256 path: modern PyJWT refuses to use a PEM/ASN.1-shaped
string as an HMAC key specifically to block this attack. Plenty of
real-world code doesn't get that check for free -- a custom verifier, an
older library, a different language's JWT package -- which is exactly
what's being reproduced here.)
"""
import base64
import hashlib
import hmac
import json
import time

import jwt

from . import config


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_decode(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)


class TokenError(Exception):
    pass


def issue_token(username: str, role: str, expires_in: int = 3600) -> str:
    now = int(time.time())
    payload = {
        "iss": config.ISSUER,
        "aud": config.CLIENT_ID,
        "sub": username,
        "preferred_username": username,
        "role": role,
        "iat": now,
        "exp": now + expires_in,
    }
    return jwt.encode(
        payload,
        config.PRIVATE_KEY_PEM,
        algorithm="RS256",
        headers={"kid": config.KID},
    )


def _verify_hs256(token: str) -> dict:
    try:
        header_b64, payload_b64, sig_b64 = token.split(".")
    except ValueError:
        raise TokenError("malformed token")

    signing_input = f"{header_b64}.{payload_b64}".encode()
    expected_sig = hmac.new(
        config.PUBLIC_KEY_PEM.encode(), signing_input, hashlib.sha256
    ).digest()
    got_sig = _b64url_decode(sig_b64)
    if not hmac.compare_digest(expected_sig, got_sig):
        raise TokenError("signature verification failed")

    claims = json.loads(_b64url_decode(payload_b64))
    if claims.get("aud") != config.CLIENT_ID:
        raise TokenError("invalid audience")
    if claims.get("exp", 0) < time.time():
        raise TokenError("token expired")
    return claims


def verify_token(token: str) -> dict:
    try:
        header = jwt.get_unverified_header(token)
    except jwt.PyJWTError as exc:
        raise TokenError(str(exc))

    alg = header.get("alg", "RS256")
    if alg == "HS256":
        return _verify_hs256(token)

    try:
        return jwt.decode(
            token,
            key=config.PUBLIC_KEY_PEM,
            algorithms=["RS256"],
            audience=config.CLIENT_ID,
        )
    except jwt.PyJWTError as exc:
        raise TokenError(str(exc))
