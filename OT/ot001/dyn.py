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
        s.tid=(s.tid+1)&0xffff; return body
    def rd(s,a,c):
        b=s.tr(struct.pack(">BHH",3,a,c))
        if b[0]&0x80: return None
        n=b[1]; return list(struct.unpack(">"+"H"*(n//2),b[2:2+n]))
    def wr(s,a,v):
        b=s.tr(struct.pack(">BHH",6,a,v))
        return "E%d"%b[1] if b[0]&0x80 else "OK"
    def close(s): s.s.close()

def nz(r):
    return {i:v for i,v in enumerate(r) if v}

print("### A: setpoint 100 -> watch reg1")
m=MB(); print(" wr0=100",m.wr(0,100))
for i in range(20):
    r=m.rd(0,8); print("  t=%.1f regs=%s"%(i*0.5,nz(r))); time.sleep(0.5)
m.close()

print("\n### B: exact reg0 max 200..250")
for v in (200,210,220,230,240,245,248,249,250):
    m=MB(); r=m.wr(0,v); st=m.rd(0,2); m.close(); print("  %d %s %s"%(v,r,st))

print("\n### C: write reg1=11100 once, watch 15s")
m=MB(); print(" wr1=11100",m.wr(1,11100))
for i in range(30):
    r=m.rd(0,8); print("  t=%.1f regs=%s"%(i*0.5,nz(r))); time.sleep(0.5)
m.close()

print("\n### D: hold reg1=11100 every 0.2s for 30s, watch reg0..7 + scan for new nonzero")
m=MB()
start=time.time(); lastchange={}
while time.time()-start<30:
    m.wr(1,11100)
    r=m.rd(0,64)
    n=nz(r)
    print("  t=%.1f %s"%(time.time()-start, n))
    time.sleep(0.2)
m.close()
