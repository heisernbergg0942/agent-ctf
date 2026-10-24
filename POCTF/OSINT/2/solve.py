#!/usr/bin/env python3
"""Solve A Borrowed Name from the verified January 2026 appearance."""
import os
import re
import requests

BASE = "https://pointeroverflowctf.com/challenges/a-borrowed-name"
session = os.environ["POCTF_SESSION"]
headers = {"Cookie": f"session={session}", "Origin": "https://pointeroverflowctf.com"}
answer = requests.post(f"{BASE}/answer", headers=headers, json={"answer": "Nassau"}, timeout=20)
answer.raise_for_status()
flag = re.search(r"POCTF\{[^}]+\}", answer.text).group(0)
submit = requests.post(f"{BASE}/submit", headers=headers, json={"flag": flag}, timeout=20)
submit.raise_for_status()
assert submit.json()["correct"], submit.text
print(f"[+] FLAG: {flag}")
