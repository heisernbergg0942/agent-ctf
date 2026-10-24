#!/usr/bin/env python3
"""Recover the validated DNS TXT fragments and decode the proof token."""

import base64
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
zone = json.loads((HERE / "zone_dump.json").read_text())
changes = json.loads((HERE / "ops_changelog.json").read_text())

serial_by_host = {entry["host"]: entry["change_serial"] for entry in changes["entries"]}
fragments = []
for record in zone["records"]:
    if record.get("type") != "TXT" or "serial_ref" not in record:
        continue
    if record["serial_ref"] != serial_by_host.get(record["name"]):
        continue
    value = record["value"]
    if not value.startswith("frag="):
        continue
    fragments.append((record["serial_ref"], record["name"], value.removeprefix("frag=")))

fragments.sort()
encoded = "".join(fragment for _, _, fragment in fragments)
flag = base64.b32decode(encoded).decode("ascii")

for serial, host, _ in fragments:
    print(f"[+] trusted: {serial} {host}")
print(f"[+] FLAG: {flag}")
