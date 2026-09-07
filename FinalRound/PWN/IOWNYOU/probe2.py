#!/usr/bin/env python3
from pwn import *
context.log_level = 'error'

def interact(cmds):
    p = process('./dist/iown')
    out = p.recvuntil(b'ledger>', timeout=2)
    for c in cmds:
        if isinstance(c, bytes):
            p.sendline(c)
            try:
                out += p.recvuntil(b'ledger>', timeout=2)
            except EOFError:
                out += p.recvall(timeout=1)
                break
        else:
            # raw bytes after prompt substring
            p.send(c)
            try:
                out += p.recvuntil(b'ledger>', timeout=2)
            except EOFError:
                out += p.recvall(timeout=1)
                break
    p.close()
    return out.decode(errors='replace')

print(interact([
    b'pledge', b'16', b'A'*16,
    b'display 0',
    b'appraise 0',
    b'catalog',
    b'amend 0', b'B'*16,
    b'display 0',
    b'audit',
    b'redeem 0',
    b'display 0',
    b'close',
]))
