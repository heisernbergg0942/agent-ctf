#!/usr/bin/env python3
"""Do nonces repeat across sessions? Grab the first few sigs of each signer
in two independent sessions and compare r values."""
import json, re, sys
from pwn import remote, context

context.log_level = "error"
HOST, PORT = "54.169.167.140", 31429
N_PER = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def session(order):
    io = remote(HOST, PORT)
    b = io.recvuntil(b"END_COUNCIL_JSON", timeout=20).decode()
    c = json.loads(re.search(r"BEGIN_COUNCIL_JSON(.*?)END_COUNCIL_JSON", b, re.S).group(1))
    for sid in order:
        for _ in range(N_PER):
            io.sendline(b"1 %d" % sid)
    blob = b""
    while blob.count(b'"used"') < len(order) * N_PER:
        try:
            ch = io.recv(timeout=8)
        except Exception:
            break
        if not ch:
            break
        blob += ch
    io.sendline(b"q"); io.close()
    sg = [json.loads(m) for m in re.findall(r'\{"left".*?\}', blob.decode("utf-8", "replace"))]
    return c["session"], sg


s1, a = session(range(7))
s2, b = session(range(7))
print("sessions:", s1, s2)
json.dump({"a": a, "b": b}, open("cross.json", "w"))

ra = {}
for x in a:
    ra.setdefault(x["r"], []).append(("A", x["signer_id"], x["used"]))
hits = 0
for x in b:
    if x["r"] in ra:
        hits += 1
        print("R-COLLISION across sessions:", ra[x["r"]], "<->", ("B", x["signer_id"], x["used"]))
print("collisions:", hits)

# also compare position-by-position
for i in range(min(len(a), len(b))):
    if a[i]["r"] == b[i]["r"]:
        print("same r at index", i, "signer", a[i]["signer_id"])
