import base64
import os

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

FLAG = os.environ.get("FLAG") or "KTORM{K3YCL0ACK_CAnN0OT_0PeN_Y4OR_Hea$T}"
APP_SECRET_KEY = os.environ.get("APP_SECRET_KEY") or os.urandom(32).hex()

REALM = "cinekh"
CLIENT_ID = "cinekh-tickets-app"
ISSUER = f"/realms/{REALM}"
KID = "cinekh-signing-key-1"

DEMO_USERNAME = "moviefan"
DEMO_PASSWORD = "popcorn123"

# One RSA keypair per process start -- this stands in for a Keycloak
# realm's signing key. The public half is intentionally exposed at the
# JWKS endpoint below, exactly like a real IdP would.
_private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PRIVATE_KEY_PEM = _private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
).decode()
PUBLIC_KEY_PEM = _private_key.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo,
).decode()


def _b64url_uint(n: int) -> str:
    length = (n.bit_length() + 7) // 8
    return base64.urlsafe_b64encode(n.to_bytes(length, "big")).rstrip(b"=").decode()


def jwks() -> dict:
    pub_numbers = _private_key.public_key().public_numbers()
    return {
        "keys": [
            {
                "kid": KID,
                "kty": "RSA",
                "alg": "RS256",
                "use": "sig",
                "n": _b64url_uint(pub_numbers.n),
                "e": _b64url_uint(pub_numbers.e),
            }
        ]
    }
