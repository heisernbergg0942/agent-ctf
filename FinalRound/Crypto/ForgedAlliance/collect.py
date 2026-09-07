#!/usr/bin/env python3
"""Collect signatures from every council signer in one session -> sigs.json."""
import json, re, sys
from pwn import remote, context

context.log_level = "error"
HOST, PORT = "54.169.167.140", 31429
N_PER = int(sys.argv[1]) if len(sys.argv) > 1 else 40

io = remote(HOST, PORT)
banner = io.recvuntil(b"END_COUNCIL_JSON", timeout=20).decode("utf-8", "replace")
council = json.loads(re.search(r"BEGIN_COUNCIL_JSON(.*?)END_COUNCIL_JSON", banner, re.S).group(1))
print("session", council["session"], "budget", council["signature_budget"])

nsigners = len(council["signers"])
for sid in range(nsigners):
    for _ in range(N_PER):
        io.sendline(b"1 %d" % sid)

blob = b""
while True:
    try:
        chunk = io.recv(timeout=8)
    except Exception:
        break
    if not chunk:
        break
    blob += chunk
    if blob.count(b'"used"') >= nsigners * N_PER:
        break
io.sendline(b"q")
io.close()

text = blob.decode("utf-8", "replace")
sigs = [json.loads(m) for m in re.findall(r'\{"left".*?\}', text)]
json.dump({"council": council, "sigs": sigs}, open("sigs.json", "w"), indent=1)
print("collected", len(sigs))

seen = {}
for s in sigs:
    seen.setdefault(s["r"], []).append(s["signer_id"])
dups = {r: v for r, v in seen.items() if len(v) > 1}
print("duplicate r groups:", len(dups))
for r, v in list(dups.items())[:15]:
    print("  signers", v, "r", r[:26] + "...")
