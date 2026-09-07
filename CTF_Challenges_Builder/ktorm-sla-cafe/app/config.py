"""Static and runtime configuration for KTORM SLA Café."""
import hashlib
import os
import secrets

import pyotp

# --- Stage 1: Something You Know -------------------------------------------------
EMPLOYEE_USERNAME = "barista"
EMPLOYEE_PASSWORD = "northpole123"
EMPLOYEE_PASSWORD_SHA256 = hashlib.sha256(EMPLOYEE_PASSWORD.encode()).hexdigest()

# --- Stage 2: Something You Have --------------------------------------------------
ORACLE_KEY = "Cafe_Kt0$M_SlAA_FrEE_Egg"
TOTP_DIGITS = 6
TOTP_INTERVAL = 30
# A fresh, unguessable TOTP secret is minted every time the process starts.
# Players are never meant to learn it directly -- the intended path is the
# HMAC oracle leaked by the debug endpoint, not the secret itself.
TOTP_SECRET = pyotp.random_base32()
TOTP = pyotp.TOTP(TOTP_SECRET, digits=TOTP_DIGITS, interval=TOTP_INTERVAL, digest=hashlib.sha256)

# --- Stage 3: Something You Are (WebAuthn) ----------------------------------------
RP_ID = os.environ.get("RP_ID", "localhost")
RP_NAME = "KTORM SLA Café"
ORIGIN = os.environ.get("ORIGIN", f"http://{RP_ID}:5000")
MANAGER_USERNAME = "bunchayyy"


def webauthn_user_handle(username: str) -> bytes:
    """Base64URL(SHA1(lowercase_username)) per the challenge spec, returned as raw bytes."""
    return hashlib.sha1(username.strip().lower().encode()).digest()


MANAGER_USER_HANDLE = webauthn_user_handle(MANAGER_USERNAME)

# --- Flag / secrets ----------------------------------------------------------------
FLAG = os.environ.get("FLAG") or "KTORM{ICE_AMeREcano_Sugar70%_4$FOR_y0U}"
APP_SECRET_KEY = os.environ.get("APP_SECRET_KEY") or secrets.token_hex(32)

# --- Stage bookkeeping ---------------------------------------------------------------
STAGE_START = 0
STAGE_LOGGED_IN = 1
STAGE_TOTP_OK = 2
STAGE_PASSKEY_READY = 3
STAGE_MANAGER = 4

SESSION_COOKIE_NAME = "sla_session"
