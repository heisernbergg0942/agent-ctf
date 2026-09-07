#!/usr/bin/env python3
from pwn import *
context.log_level = 'error'

def new():
    return process('./dist/iown')

def menu(p):
    return p.recvuntil(b'ledger>')

def do(p, cmd, after=None):
    p.sendline(cmd)
    if after is None:
        return p.recvuntil(b'ledger>').decode(errors='replace')
    else:
        return p.recvuntil(after).decode(errors='replace')

def raw(p, data):
    p.send(data)

p = new()
print(menu(p).decode(errors='replace'), end='')
# pledge id 0 size 16 desc
print(do(p, b'pledge'), end='')
p.sendline(b'16')
p.recvuntil(b'description:')
p.send(b'A'*16)
print(p.recvuntil(b'ledger>').decode(errors='replace'), end='')

print(do(p, b'display 0'), end='')
print(do(p, b'appraise 0'), end='')
print(do(p, b'catalog'), end='')
print(do(p, b'amend 0'), end='')
# amend may ask reword?
p.recvuntil(b'reword:')
p.send(b'B'*16)
print(p.recvuntil(b'ledger>').decode(errors='replace'), end='')
print(do(p, b'display 0'), end='')
print(do(p, b'audit'), end='')
print(do(p, b'redeem 0'), end='')
print(do(p, b'display 0'), end='')
print(do(p, b'close'), end='')
p.close()
