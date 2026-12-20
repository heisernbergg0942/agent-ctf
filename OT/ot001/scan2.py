#!/usr/bin/env python3
import socket, struct, sys, json

HOST="169.58.126.107"; PORT=6000; UNIT=1
def mbap(tid,pdu): return struct.pack(">HHHB",tid,0,len(pdu)+1,UNIT)+pdu
def rx(s,n):
    b=b""
    while len(b)<n:
        c=s.recv(n-len(b))
        if not c: raise EOFError
        b+=c
    return b
def tr(s,tid,pdu):
    s.sendall(mbap(tid,pdu)); h=rx(s,7); t,p,l,u=struct.unpack(">HHHB",h); return rx(s,l-1)
def rr(s,tid,fc,a,c):
    b=tr(s,tid,struct.pack(">BHH",fc,a,c))
    if b[0]&0x80: return None
    n=b[1]; return struct.unpack(">"+"H"*(n//2),b[2:2+n])
def rb(s,tid,fc,a,c):
    b=tr(s,tid,struct.pack(">BHH",fc,a,c))
    if b[0]&0x80: return None
    n=b[1]; d=b[2:2+n]; return [(d[i//8]>>(i%8))&1 for i in range(c)]

s=socket.create_connection((HOST,PORT),timeout=5); tid=1
for fc,name in ((3,"HOLD"),(4,"INPUT")):
    print("==",name,"==")
    a=0
    while a<260:
        v=rr(s,tid,fc,a,100); tid+=1
        if v is None:
            # probe single to find end
            vv=rr(s,tid,fc,a,1); tid+=1
            if vv is None: print("  end at",a); break
            v=vv
        nz=[(a+i,x) for i,x in enumerate(v) if x]
        print("  %d..%d:"%(a,a+len(v)-1), nz if nz else "zero")
        a+=len(v)
for fc,name in ((1,"COILS"),(2,"DI")):
    print("==",name,"==")
    a=0
    while a<260:
        v=rb(s,tid,fc,a,64); tid+=1
        if v is None:
            vv=rb(s,tid,fc,a,1); tid+=1
            if vv is None: print("  end at",a); break
            v=vv
        on=[a+i for i,x in enumerate(v) if x]
        print("  %d..%d:"%(a,a+len(v)-1), on if on else "off")
        a+=len(v)
s.close()
