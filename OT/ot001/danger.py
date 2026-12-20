#!/usr/bin/env python3
import socket, struct, time, re, sys

HOST="169.58.126.107"; PORT=6000
class MB:
    def __init__(s):
        s.s=socket.create_connection((HOST,PORT),timeout=5); s.tid=1
    def tr(s,pdu):
        s.s.settimeout(4)
        s.s.sendall(struct.pack(">HHHB",s.tid,0,len(pdu)+1,1)+pdu)
        b=b""
        while len(b)<7:
            c=s.s.recv(7-len(b))
            if not c: raise EOFError
            b+=c
        t,p,l,u=struct.unpack(">HHHB",b); body=b""
        while len(body)<l-1:
            c=s.s.recv(l-1-len(body)); body+=c
        s.tid=(s.tid+1)&0xffff; return body
    def rd(s,a,c):
        b=s.tr(struct.pack(">BHH",3,a,c))
        if b[0]&0x80: return None
        n=b[1]; return list(struct.unpack(">"+"H"*(n//2),b[2:2+n]))
    def wr16(s,a,vals):
        pdu=struct.pack(">BHHB",16,a,len(vals),len(vals)*2)+struct.pack(">"+"H"*len(vals),*vals)
        b=s.tr(pdu); return ("E%d"%b[1]) if b[0]&0x80 else "OK"
    def close(s): s.s.close()

def ascii_runs(regs, lo, hi):
    out=set()
    bs_be=b"".join(struct.pack(">H",v) for v in regs[lo:hi])
    bs_le=b"".join(struct.pack("<H",v) for v in regs[lo:hi])
    for tag,bs in (("BE",bs_be),("LE",bs_le)):
        for m in re.finditer(rb"[ -~]{4,}", bs):
            out.add((tag,m.start(),m.group().decode()))
    return out

m=MB()
print("[*] set setpoint 11100 via multi-write (reg0=11100, reg1=0, keep reg3=1)")
print("    ->", m.wr16(0,[11100,0,1]))
start=time.time()
ever=set()
lasthi=0
try:
    while time.time()-start < 180:
        t=time.time()-start
        # keep setpoint pinned high
        m.wr16(0,[11100,0,1])
        full=[]
        for a in (0,100,200):
            c=min(100,256-a)
            r=m.rd(a,c)
            full += r if r else [0]*c
        hi=full[1]
        if t-lasthi>=4 or hi<5000:
            print("t=%6.1f sp=%d conc=%d st2=%d st3=%d highregs=%s"%(t,full[0],full[1],full[2],full[3],
                  {i:v for i,v in enumerate(full) if v and i>3}))
            lasthi=t
        for run in ascii_runs(full,0,len(full)):
            if run not in ever:
                ever.add(run); print("   [ASCII] t=%.1f %s"%(t,run))
        time.sleep(1.5)
except KeyboardInterrupt:
    pass
print("done")
