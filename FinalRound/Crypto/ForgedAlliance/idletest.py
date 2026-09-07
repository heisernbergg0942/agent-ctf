#!/usr/bin/env python3
"""Does a session survive a long idle gap? We must hold it open while reducing."""
import json, re, time, sys
from pwn import remote, context

context.log_level = "error"
io = remote("54.169.167.140", 31429)
io.recvuntil(b"END_COUNCIL_JSON", timeout=20)
io.sendline(b"1 0")
first = io.recvline(timeout=15).decode()
print("t=0 ok:", '"r"' in first, flush=True)

for wait in (120, 180, 300):
    time.sleep(wait)
    try:
        io.sendline(b"1 0")
        line = io.recvline(timeout=25).decode()
        print("after %ds idle -> %s" % (wait, "alive" if '"r"' in line else repr(line[:80])), flush=True)
    except Exception as e:
        print("after %ds idle -> DEAD (%s)" % (wait, type(e).__name__), flush=True)
        sys.exit()
io.close()
