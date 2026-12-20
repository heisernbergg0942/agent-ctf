#!/usr/bin/env python3
import socket, struct

HOST="169.58.126.107"; PORT=6000
def mbap(tid,pdu,unit): return struct.pack(">HHHB",tid,0,len(pdu)+1,unit)+pdu
def rx(s,n):
    b=b""
    while len(b)<n:
        c=s.recv(n-len(b))
        if not c: raise EOFError
        b+=c
    return b
def tr(s,tid,pdu,unit=1,timeout=4):
    s.settimeout(timeout); s.sendall(mbap(tid,pdu,unit))
    h=rx(s,7); t,p,l,u=struct.unpack(">HHHB",h); return u,rx(s,l-1)
def rr(s,tid,a,c,unit=1):
    u,b=tr(s,tid,struct.pack(">BHH",3,a,c),unit)
    if b[0]&0x80: return ("EXC",b[1])
    n=b[1]; return struct.unpack(">"+"H"*(n//2),b[2:2+n])
def wr(s,tid,a,v,unit=1):
    u,b=tr(s,tid,struct.pack(">BHH",6,a,v),unit)
    return b.hex()

s=socket.create_connection((HOST,PORT),timeout=5); tid=1
print("-- unit probes --")
for unit in (0,1,2,255,247):
    try:
        print("unit",unit,rr(s,tid,0,10,unit))
    except Exception as e:
        print("unit",unit,"ERR",e)
    tid+=1
print("-- write reg200=0x1234 then read --")
print("wr:",wr(s,tid,200,0x1234)); tid+=1
print("rd200:",rr(s,tid,200,1)); tid+=1
print("-- write reg0=0x1234 then read 0..10 --")
print("wr:",wr(s,tid,0,0x1234)); tid+=1
print("rd:",rr(s,tid,0,10)); tid+=1
print("-- read 0..255 full --")
print(rr(s,tid,0,64)); tid+=1
print(rr(s,tid,64,64)); tid+=1
print(rr(s,tid,128,64)); tid+=1
print(rr(s,tid,192,64)); tid+=1
s.close()
