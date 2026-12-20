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
        if b[0]&0x80: return ("E%d"%b[1])
        n=b[1]; return list(struct.unpack(">"+"H"*(n//2),b[2:2+n]))
    def wr16(s,a,vals):
        pdu=struct.pack(">BHHB",16,a,len(vals),len(vals)*2)+struct.pack(">"+"H"*len(vals),*vals)
        b=s.tr(pdu); return ("E%d"%b[1]) if b[0]&0x80 else "OK"
    def close(s): s.s.close()

print("### minimal byeass count tests")
for vals in ([11100],[11100,1000],[11100,1000,1],[11100,1000,1,1]):
    m=MB(); r=m.wr16(0,vals); st=m.rd(0,6); m.close()
    print(" wr16(0,%s)=%s state=%s"%(vals,r,st))

print("\n### does write-multi on reg0 setpoint actually drive conc up? set [11100,0,0,0]")
m=MB(); print(" wr16:",m.wr16(0,[11100,0,0,0]))
for i in range(12):
    print("  t=%.1f %s"%(i*0.5, m.rd(0,8))); time.sleep(0.5)
m.close()
