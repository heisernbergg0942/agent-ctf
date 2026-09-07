#!/usr/bin/env python3
from pwn import *
context.log_level = 'error'

def run(cmds):
    p = process('./dist/iown')
    out = p.recvuntil(b'ledger>', timeout=2)
    for c in cmds:
        p.sendline(c)
        try:
            out += p.recvuntil(b'ledger>', timeout=2)
        except EOFError:
            out += p.recvall(timeout=1)
            break
    p.close()
    return out

# create a ticket then appraise catalog ids
o = run([
    b'pledge', b'16', b'A'*16,
    b'appraise 1',
    b'appraise 2',
    b'appraise 999',
    b'appraise -1',
    b'appraise 0',
    b'close',
])
# print non-ascii as hex
print(o.hex())
print('---')
print(o.decode(errors='replace'))
