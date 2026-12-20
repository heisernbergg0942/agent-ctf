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
    def wr(s,a,v):
        b=s.tr(struct.pack(">BHH",6,a,v)); return "E%d"%b[1] if b[0]&0x80 else "OK"
    def wr16(s,a,vals):
        pdu=struct.pack(">BHHB",16,a,len(vals),len(vals)*2)+struct.pack(">"+"H"*len(vals),*vals)
        b=s.tr(pdu); return ("E%d"%b[1]) if b[0]&0x80 else "OK"
    def wrf(s,fc,addr,val):
        # fc 6 style with arbitrary fc
        b=s.tr(struct.pack(">BHH",fc,addr,val)); return b.hex()
    def mask(s,a,andm,orm):
        b=s.tr(struct.pack(">BHHH",22,a,andm,orm)); return b.hex()
    def close(s): s.s.close()

print("### fc16 write-multiple on reg0 = [11100]")
m=MB(); print(" wr16:",m.wr16(0,[11100])); print(" rd:",m.rd(0,4)); m.close()

print("\n### fc16 reg0 = [11100,11100,11100,11100]")
m=MB(); print(" wr16:",m.wr16(0,[11100]*4)); print(" rd:",m.rd(0,6)); m.close()

print("\n### fc16 reg0..3 = [100,11100,1,1] (keep setpoint sane, set conc high)")
m=MB(); print(" wr16:",m.wr16(0,[100,11100,1,1])); print(" rd:",m.rd(0,8)); m.close()

print("\n### mask write reg0 and=0 or=11100")
m=MB(); print(" mask:",m.mask(0,0x0000,11100)); print(" rd:",m.rd(0,4)); m.close()

print("\n### refine reg0 max 200..210")
for v in range(200,211):
    m=MB(); r=m.wr(0,v); st=m.rd(0,2); m.close(); print("  %d %s %s"%(v,r,st))

print("\n### various fc single writes to reg0")
for fc in (6,5,15,16,22,23):
    m=MB()
    try:
        b=m.tr(struct.pack(">BHH",fc,0,11100)); print("  fc%d -> %s"%(fc,b.hex()))
    except Exception as e:
        print("  fc%d ERR %s"%(fc,e))
    print("     rd0:",m.rd(0,2)); m.close()
