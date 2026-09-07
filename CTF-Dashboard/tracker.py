"""tracker.py — per-challenge status/flag/notes store (.ctf-tracker.json).

Maps a workspace-relative challenge path to:
  {status: solved|in-progress|not-solved|decoy, flag: str|None,
   notes: str, updated: iso8601}
"""

from __future__ import annotations

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

WORKSPACE = Path(
    os.environ.get("CTF_DASHBOARD_WORKSPACE", Path(__file__).resolve().parent.parent)
).resolve()
STORE = WORKSPACE / ".ctf-tracker.json"

VALID_STATUSES = {"solved", "in-progress", "not-solved", "decoy", ""}

_lock = threading.Lock()


def _load() -> dict:
    try:
        data = json.loads(STORE.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save(data: dict) -> None:
    tmp = STORE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
    tmp.replace(STORE)


def all_entries() -> dict:
    with _lock:
        return _load()


def get(path: str) -> dict:
    with _lock:
        return _load().get(path, {})


def put(path: str, status: str = "", flag: str = "", notes: str = "",
        star: bool | None = None, target: str = "") -> dict:
    if status not in VALID_STATUSES:
        raise ValueError(f"invalid status: {status!r}")
    rel = str(Path(path))
    if rel.startswith("/") or ".." in Path(rel).parts:
        raise ValueError("invalid challenge path")
    with _lock:
        data = _load()
        entry = data.get(rel, {})
        if status:
            entry["status"] = status
        elif "status" not in entry:
            entry["status"] = "not-solved"
        if flag:
            entry["flag"] = flag
        if notes:
            entry["notes"] = notes
        if star is not None:
            entry["star"] = bool(star)
        if target:
            entry["target"] = target
        entry["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        data[rel] = entry
        _save(data)
        return entry


def seed_from_scan(challenges: list[dict]) -> int:
    """Create default entries for scanned challenges that have none.

    Status defaults to 'solved' when a flag is known, else 'not-solved'.
    Existing entries are never overwritten. Returns count of new entries.
    """
    with _lock:
        data = _load()
        added = 0
        for c in challenges:
            p = c["path"]
            if p in data:
                continue
            data[p] = {
                "status": "solved" if c.get("flag") else "not-solved",
                "flag": c.get("flag") or "",
                "notes": "",
                "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            added += 1
        if added:
            _save(data)
        return added
