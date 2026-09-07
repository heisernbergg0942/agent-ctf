"""Stage 2 -- Something You Have.

The server holds a real SHA-256 TOTP secret that players never see. The
'debug' oracle leaks HMAC-SHA256(ORACLE_KEY, current_code) instead of the
code itself, so a player who has recovered ORACLE_KEY from the debug JS
bundle can recover the current code by brute-forcing all 10**6 candidates
and matching the HMAC, offline, inside the 30 second window.
"""
import hmac
import hashlib

from . import config


def current_code() -> str:
    return config.TOTP.now()


def is_valid(code: str) -> bool:
    return config.TOTP.verify(code, valid_window=0)


def oracle_hmac(code: str) -> str:
    return hmac.new(config.ORACLE_KEY.encode(), code.encode(), hashlib.sha256).hexdigest()
