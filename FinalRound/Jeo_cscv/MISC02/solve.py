#!/usr/bin/env python3
"""
MISC02 - "I NEED coffee" (CSCV 2026 Jeopardy Finals)

The challenge description hides a flag in Unicode TAG characters
(U+E0100..U+E017F block). Each tag char encodes one byte of an
intermediate string as  offset = ord(ch) - 0xE0100.

The intermediate string is then Caesar-shifted by +16 (mod 256,
applied to every byte including 0x20=space -> '0').

Layers:
  1. filter tag chars, subtract 0xE0100
  2. add 16 to every character
  3. the payload is repeated 3x, take one block

Run from this directory:  python3 solve.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "..", "challenges.json")


def decode(desc: str) -> str:
    tags = [ch for ch in desc if 0xE0100 <= ord(ch) <= 0xE017F]
    if not tags:
        raise SystemExit("no tag characters found")
    stage1 = "".join(chr(ord(ch) - 0xE0100) for ch in tags)
    stage2 = "".join(chr(ord(ch) + 16) for ch in stage1)
    return stage2


def main():
    with open(MANIFEST, encoding="utf-8") as fh:
        challenges = json.load(fh)
    chall = next(c for c in challenges if c["name"] == "MISC02")
    plain = decode(chall["description"])
    m = re.search(r"CSCV2026\{[^}]+\}", plain)
    if not m:
        raise SystemExit(f"flag not found in: {plain!r}")
    print(f"[+] FLAG: {m.group(0)}")


if __name__ == "__main__":
    main()
