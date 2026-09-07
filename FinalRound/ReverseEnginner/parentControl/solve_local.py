#!/usr/bin/env python3
"""
parentControl - confirmed offline findings (host 54.179.146.251:31395 unreachable
as of this run; re-run solve_remote2.py against the 5 urls below once it's back).

5 unlock URLs (verified via Unicorn emulation of nativeEmergencyBypass -> returns 1..5):
    97b.jwzd
    6b.2oxsl
    go37.bd.9
    tntn.67d
    knano.7

Admin PIN (nativeCheckPin uses FNV-1a32, seed 0x811c9dc5, prime 0x01000193,
target 0xe760aec7):
    1337

No flag string is embedded in libparental.so or the APK -- the flag is issued
by the remote HMAC-SHA256 challenge/response service (see solve_remote2.py),
keyed by the 5 URLs above against a per-connection nonce.
"""

import hmac
import hashlib

URLS = [b"97b.jwzd", b"6b.2oxsl", b"go37.bd.9", b"tntn.67d", b"knano.7"]
PIN = "1337"


def fnv1a(s: str) -> int:
    h = 0x811C9DC5
    for c in s.encode():
        h = (h ^ c) & 0xFFFFFFFF
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


assert fnv1a(PIN) == 0xE760AEC7


def compute_hmac(nonce_hex: str, key: bytes) -> str:
    return hmac.new(key, nonce_hex.encode(), hashlib.sha256).hexdigest()


if __name__ == "__main__":
    print("urls:", URLS)
    print("pin:", PIN, "fnv1a:", hex(fnv1a(PIN)))
