#!/usr/bin/env python3
"""Well Known — recover the flag from the RFC 9116 security.txt."""
import re
import sys

import requests

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://2.31.70.16:5400"
PATH = "/.well-known/security.txt"


def main() -> int:
    r = requests.get(BASE + PATH, timeout=15)
    print(f"[*] {BASE + PATH} -> {r.status_code}")
    r.raise_for_status()
    print(r.text.rstrip())
    m = re.search(r"crest\{[^}]+\}", r.text)
    if not m:
        print("[-] no crest{...} token found")
        return 1
    print(f"[+] FLAG: {m.group(0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
