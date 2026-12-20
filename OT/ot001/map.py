#!/usr/bin/env python3
import socket, struct, sys

HOST="169.58.126.107"; PORT=6000
def mbap(tid,pdu,unit=1): return struct.pack(">HHHB",tid,0,len(pdu)+1,unit)+pdu
def rx(s,n):
    b=b""
    while len(b)<n:
        c=s.recv(n-len(b))
        if not c: raise EOFError
        b+=c
    return b
def tr(s,tid,pdu,unit=1,timeout=4):
    s.settimeout(timeout); s.sendall(mbap(tid,pdu,unit))
    h=rx(s,7); t,p,l,u=struct.unpack(">HHHB",h); return rx(s,l-1)
def rr(s,tid,a,c):
    b=tr(s,tid,struct.pack(">BHH",3,a,c))
    if b[0]&0x80: return ("E%d"%b[1])
    n=b[1]; return struct.unpack(">"+"H"*(n//2),b[2:2+n])
def wr(s,tid,a,v):
    b=tr(s,tid,struct.pack(">BHH",6,a,v))
    if b[0]&0x80: return "E%d"%b[1]
    return "OK"

s=socket.create_connection((HOST,PORT),timeout=5); tid=1
# persistence check
print("read 200 (fresh conn):", rr(s,tid,0,0)); tid+=1
print("read 195..205:", rr(s,tid,195,11)); tid+=1

vals=[0,1,2,3,5,10,25,50,100,200,500,1000,5000,11100,65535]
for a in range(0,40):
    res=[]
    for v in vals:
        r=wr(s,tid,a,v); tid+=1
        res.append("%d:%s"%(v,r))
    print("reg %3d  %s"%(a, " ".join(res)))
    print("     state:", rr(s,tid,0,16)); tid+=1
s.close()
