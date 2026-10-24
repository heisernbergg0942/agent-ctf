#!/usr/bin/env python3
"""Reproduce Leap of Faith's shipped client-side completion flow."""

from __future__ import annotations

import json
from pathlib import Path

import requests


BASE = "https://pointeroverflowctf.com/api/challenges/47"


def header_value(filename: str) -> str:
    value = Path(filename).read_text(encoding="utf-8").strip()
    if not value:
        raise RuntimeError(f"{filename} is empty")
    return value


def main() -> None:
    headers = {
        "X-POCTF-GAME-TOKEN": header_value("game.token"),
        "X-POCTF-TEAM-KEY": header_value("team.key"),
    }
    instance = requests.get(f"{BASE}/instance", headers=headers, timeout=15)
    instance.raise_for_status()
    nonce = instance.json().get("nonce")
    if not isinstance(nonce, str) or not nonce:
        raise RuntimeError("instance response did not contain a nonce")
    headers["X-POCTF-CHALLENGE-NONCE"] = nonce
    complete = requests.post(f"{BASE}/complete", headers=headers, json={}, timeout=15)
    complete.raise_for_status()
    result = complete.json()
    print(json.dumps(result, indent=2, sort_keys=True))
    marker = result.get("marker")
    if isinstance(marker, str) and marker.startswith("POCTF{"):
        print(f"[+] FLAG: {marker}")
    else:
        raise RuntimeError("completion response did not contain a POCTF marker")


if __name__ == "__main__":
    main()
