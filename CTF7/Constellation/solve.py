#!/usr/bin/env python3
"""Identify the account directly connected to every named target."""

import base64
import json
from pathlib import Path


data = json.loads((Path(__file__).resolve().parent / "nodebook_export.json").read_text())
anchors = {"kestrel", "fennec", "quartz"}
neighbors = {anchor: set() for anchor in anchors}

for left, right in data["connections"]:
    if left in anchors:
        neighbors[left].add(right)
    if right in anchors:
        neighbors[right].add(left)

candidates = set.intersection(*neighbors.values())
assert len(candidates) == 1, candidates
candidate = candidates.pop()
bios = {user["handle"]: user["bio"] for user in data["users"]}
flag = base64.b64decode(bios[candidate]).decode("ascii")

print(f"[+] common neighbor: {candidate}")
print(f"[+] FLAG: {flag}")
