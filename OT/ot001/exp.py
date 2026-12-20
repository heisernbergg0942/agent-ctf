#!/usr/bin/env python3
import socket, struct, time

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
        s.tid=(s.tid+1)&0xffff
        return body
    def rd(s,a,c):
        b=s.tr(struct.pack(">BHH",3,a,c))
        if b[0]&0x80: return None
        n=b[1]; return list(struct.unpack(">"+"H"*(n//2),b[2:2+n]))
    def wr(s,a,v):
        b=s.tr(struct.pack(">BHH",6,a,v))
        return "E%d"%b[1] if b[0]&0x80 else "OK"
    def wr16(s,a,vals):
        pdu=struct.pack(">BHHB",16,a,len(vals),len(vals)*2)+struct.pack(">"+"H"*len(vals),*vals)
        b=s.tr(pdu)
        return "E%d"%b[1] if b[0]&0x80 else "OK"
    def close(s): s.s.close()

def show(tag,regs,n=24):
    nz=[(i,v) for i,v in enumerate(regs[:n]) if v]
    print("  %-18s %s"%(tag, nz if nz else "all0"))

print("### idle behavior, fresh conn, sample 0..23 every 1s")
m=MB()
for i in range(8):
    show("t=%ds"%i, m.rd(0,24)); time.sleep(1)
m.close()

print("\n### reg0 max search (fresh conns)")
for v in (200,250,255,256,300,400,401,499):
    m=MB(); r=m.wr(0,v); st=m.rd(0,3); m.close()
    print("  write0=%d -> %s state=%s"%(v,r,st))

print("\n### per-register impulse test (fresh conn each): read default, write 11100 (reg0 uses 200), sample .2s,2s")
for reg in range(0,16):
    m=MB()
    d=m.rd(0,16)
    w=m.wr(reg, 200 if reg==0 else 11100)
    time.sleep(0.2); a=m.rd(0,16)
    time.sleep(2.0); b=m.rd(0,16)
    print(" reg %2d wr=%s | default=%s"%(reg,w,d))
    print("        +0.2s=%s"%a)
    print("        +2.2s=%s"%b)
    m.close()
