#!/usr/bin/env python3
"""Does the submit path validate signer ids the same way the signing path does?"""
import json, re
from pwn import remote, context

context.log_level = "error"
HOST, PORT = "54.169.167.140", 31429

def probe(cmd):
    io = remote(HOST, PORT)
    io.recvuntil(b"END_COUNCIL_JSON", timeout=20)
    io.sendline(cmd.encode())
    out = b""
    for _ in range(4):
        try:
            out += io.recv(timeout=8)
        except Exception:
            break
    io.close()
    txt = re.sub(r"\x1b\[[0-9;]*m", "", out.decode("utf-8", "replace"))
    line = [l for l in txt.splitlines() if "]" in l or l.strip()]
    return (line[-1] if line else "<none>").strip()[:110]

cases = [
    "3 0 1 1 1 1 1",        # baseline: valid ids, bogus sigs
    "3 7 1 1 0 1 1",        # id out of range
    "3 0 1 1 7 1 1",
    "3 -1 1 1 0 1 1",       # negative (python list wraps)
    "3 0 1 1 -1 1 1",
    "3 0 1 1 -7 1 1",       # -7 == 0 under python indexing
    "3 00 1 1 0 1 1",       # string-distinct, int-same
    "3 0 1 1 0x1 1 1",
    "3 999 1 1 0 1 1",
    "3 0 1 1 +1 1 1",
    "3 0 1 1 01 1 1",
]
for c in cases:
    print(f"{c:24s} -> {probe(c)}", flush=True)
