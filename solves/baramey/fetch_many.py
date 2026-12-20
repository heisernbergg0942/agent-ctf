#!/usr/bin/env python3
import sys, json, base64, requests
T="http://hardtest.51.79.220.125.nip.io"
n=int(sys.argv[1]); prefix=sys.argv[2] if len(sys.argv)>2 else "b"
for i in range(n):
    s=requests.Session()
    r=s.get(T+"/captcha.png", timeout=10)
    ck=s.cookies.get("session")
    open(f"{prefix}{i}.png","wb").write(r.content)
    open(f"{prefix}{i}.sess","w").write(ck)
    p=ck.split(".")[0]; p+="="*(-len(p)%4)
    cid=json.loads(base64.urlsafe_b64decode(p))["captcha_id"]
    print(f"{prefix}{i}: {cid}")
