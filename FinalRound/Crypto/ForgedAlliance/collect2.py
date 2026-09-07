#!/usr/bin/env python3
"""Spend the whole budget on a few signers: collect2.py <out.json> <count> <sid> [sid...]"""
import json, re, sys
from pwn import remote, context

context.log_level = "error"
out, cnt, sids = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3:]]

io = remote("54.169.167.140", 31429)
b = io.recvuntil(b"END_COUNCIL_JSON", timeout=20).decode()
council = json.loads(re.search(r"BEGIN_COUNCIL_JSON(.*?)END_COUNCIL_JSON", b, re.S).group(1))
print("session", council["session"], flush=True)

for sid in sids:
    for _ in range(cnt):
        io.sendline(b"1 %d" % sid)

blob = b""
want = cnt * len(sids)
while blob.count(b'"used"') < want:
    try:
        ch = io.recv(timeout=10)
    except Exception:
        break
    if not ch:
        break
    blob += ch
io.sendline(b"q"); io.close()

sigs = [json.loads(m) for m in re.findall(r'\{"left".*?\}', blob.decode("utf-8", "replace"))]
json.dump({"council": council, "sigs": sigs}, open(out, "w"), indent=1)
print("collected", len(sigs), "->", out)
