#!/usr/bin/env python3
"""One submit probe per connection; record the exact rejection message."""
import json, re, sys
from pwn import remote, context

context.log_level = "error"
HOST, PORT = "54.169.167.140", 31429
N = int(open("/dev/null").read() or 0) if False else 0


def probe(label, build):
    io = remote(HOST, PORT)
    b = io.recvuntil(b"END_COUNCIL_JSON", timeout=20).decode()
    c = json.loads(re.search(r"BEGIN_COUNCIL_JSON(.*?)END_COUNCIL_JSON", b, re.S).group(1))
    n = int(c["order"])
    # grab two genuine signatures (signer 0 and 1) for material
    sigs = {}
    for sid in (0, 1):
        io.sendline(b"1 %d" % sid)
        blob = b""
        while b'"used"' not in blob:
            blob += io.recv(timeout=10)
        sigs[sid] = json.loads(re.search(r'\{"left".*?\}', blob.decode()).group(0))
    cmd = build(sigs, n, c)
    io.sendline(cmd.encode())
    try:
        out = io.recvline(timeout=15).decode(errors="replace").strip()
        if not out.strip():
            out = io.recvline(timeout=10).decode(errors="replace").strip()
    except Exception:
        out = "<no response / closed>"
    io.close()
    out = re.sub(r"\x1b\[[0-9;]*m", "", out).strip()
    print(f"{label:34s} -> {out[:150]}", flush=True)


cases = [
    ("genuine sigs, wrong message",
     lambda s, n, c: f"3 0 {s[0]['r']} {s[0]['s']} 1 {s[1]['r']} {s[1]['s']}"),
    ("same signer twice",
     lambda s, n, c: f"3 0 {s[0]['r']} {s[0]['s']} 0 {s[0]['r']} {s[0]['s']}"),
    ("r=0 s=0",
     lambda s, n, c: "3 0 0 0 1 0 0"),
    ("r=s=1",
     lambda s, n, c: "3 0 1 1 1 1 1"),
    ("r,s = n (unreduced)",
     lambda s, n, c: f"3 0 {n} {n} 1 {n} {n}"),
    ("r += n (unreduced genuine)",
     lambda s, n, c: f"3 0 {int(s[0]['r'])+n} {s[0]['s']} 1 {int(s[1]['r'])+n} {s[1]['s']}"),
    ("negative r/s",
     lambda s, n, c: f"3 0 -{s[0]['r']} -{s[0]['s']} 1 -{s[1]['r']} -{s[1]['s']}"),
    ("swapped r/s",
     lambda s, n, c: f"3 0 {s[0]['s']} {s[0]['r']} 1 {s[1]['s']} {s[1]['r']}"),
    ("signer ids 1,0 (order)",
     lambda s, n, c: f"3 1 {s[1]['r']} {s[1]['s']} 0 {s[0]['r']} {s[0]['s']}"),
]

for label, fn in cases:
    try:
        probe(label, fn)
    except Exception as e:
        print(f"{label:34s} -> ERROR {type(e).__name__}", flush=True)
