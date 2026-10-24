#!/usr/bin/env python3
"""Submit the city derived from the shadow-bearing calculation."""

from __future__ import annotations

import argparse
import os
import re

import requests


ANSWER = "https://pointeroverflowctf.com/challenges/where-light-falls/answer"
SUBMIT = "https://pointeroverflowctf.com/challenges/where-light-falls/submit"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", default=os.environ.get("POCTF_SESSION"))
    args = parser.parse_args()
    if not args.session:
        parser.error("supply --session or POCTF_SESSION")
    headers = {"Cookie": f"session={args.session}"}
    answer = requests.post(ANSWER, headers=headers, json={"city": "Delhi"}, timeout=20)
    answer.raise_for_status()
    match = re.search(r"POCTF\{[^}]+\}", answer.text)
    if not match:
        raise RuntimeError(f"city answer rejected: {answer.text}")
    flag = match.group(0)
    submitted = requests.post(SUBMIT, headers=headers, json={"flag": flag}, timeout=20)
    submitted.raise_for_status()
    if not submitted.json().get("correct"):
        raise RuntimeError(f"flag submission rejected: {submitted.text}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
