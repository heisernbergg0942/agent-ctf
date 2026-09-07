"""Runtime-generated decoys.

Everything here is regenerated fresh each time the process starts, and none
of it is load-bearing for the solution. It exists so that grepping the
source or sniffing traffic doesn't hand a player an obvious, un-noisy trail
-- the real leak points (SHA-256 password hash, ORACLE_KEY, debug HMAC) are
fixed and documented in CHALLENGE.md / writeup.md; everything below is not.
"""
import random
import secrets
import uuid

_DEVICE_MODELS = [
    "YubiKey 5C NFC", "Titan Security Key", "iPhone 15 — Face ID",
    "Pixel 8 — Fingerprint", "Windows Hello (TPM)", "SoloKey V2",
    "Galaxy S23 — Fingerprint", "iPad Pro — Face ID", "Ledger Stax",
    "Feitian ePass K9",
]

_TRIVIA = [
    "Kampot pepper is sometimes stirred into Cambodian iced coffee for a spiced finish.",
    "Angkor-era reservoirs (barays) were engineered to manage monsoon runoff.",
    "Cambodian coffee culture blends French press tradition with condensed milk.",
    "Bayon's face-towers at Angkor Thom number over 200 across 54 towers.",
    "Sugar palm syrup is a traditional Khmer sweetener older than refined sugar.",
]

_NODE_NAMES = ["sandstone", "laterite", "baray", "gopura", "naga", "apsara"]


def _rng():
    # Seeded once per process start so a given deployment is internally
    # consistent but no two deployments (or restarts) look identical.
    return random.Random(secrets.token_bytes(16))


_r = _rng()

DECOY_DEVICE_NAMES = _r.sample(_DEVICE_MODELS, k=4)
DECOY_TRIVIA = _r.choice(_TRIVIA)
DECOY_NODE = f"{_r.choice(_NODE_NAMES)}-{_r.randint(1, 9)}"
DECOY_BUILD = f"{_r.randint(1, 9)}.{_r.randint(0, 30)}.{_r.randint(0, 300)}"


def debug_envelope(real_field: str, real_value: str) -> dict:
    """Wrap a genuine leaked value among plausible-looking, meaningless noise."""
    envelope = {
        "trace_id": str(uuid.uuid4()),
        "node": DECOY_NODE,
        "build": DECOY_BUILD,
        "cache_hit": _r.choice([True, False]),
        real_field: real_value,
    }
    return envelope


def decoy_credential_id() -> str:
    return secrets.token_hex(16)
