"""Per-IP request throttle for /api/verify -- resource-exhaustion defense,
not a puzzle mechanic. Answers are historical facts found via research, not
brute-forceable in any meaningful sense; this just stops a naive script from
hammering the endpoint."""
import threading
import time
from collections import deque
from typing import Deque, Dict

WINDOW_SECONDS = 10.0
MAX_REQUESTS_PER_WINDOW = 20

_lock = threading.Lock()
_hits: Dict[str, Deque[float]] = {}


def check(key: str) -> bool:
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
