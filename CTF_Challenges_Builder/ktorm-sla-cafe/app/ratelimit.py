"""Per-session request throttle for the /api/* surface.

Not an anti-cheat measure -- the intended solve touches each /api/*
endpoint only a handful of times (login once, the debug oracle once or
twice, a couple of WebAuthn round trips). This exists purely so an
agent stuck in a retry loop, or a script that decides to brute force an
endpoint directly instead of solving it, can't hammer the process with
thousands of requests a second and burn CPU/memory. A player solving
normally will never come close to the limit.
"""
import threading
import time
from collections import deque
from typing import Deque, Dict

WINDOW_SECONDS = 10.0
MAX_REQUESTS_PER_WINDOW = 30

_lock = threading.Lock()
_hits: Dict[str, Deque[float]] = {}


def check(key: str) -> bool:
    """Record a hit for `key` and return True if it's still within budget."""
    now = time.monotonic()
    with _lock:
        window = _hits.setdefault(key, deque())
        cutoff = now - WINDOW_SECONDS
        while window and window[0] < cutoff:
            window.popleft()
        if len(window) >= MAX_REQUESTS_PER_WINDOW:
            return False
        window.append(now)
        return True
