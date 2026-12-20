#!/usr/bin/env python3
"""getcap.py            -> fetch captcha, save cap.png, print captcha_id
   login.py USER PASS C -> submit login with captcha C, print result"""
import base64, json, re, sys, requests
T="http://hardtest.51.79.220.125.nip.io"

def getcap():
    s=requests.Session()
    r=s.get(T+"/captcha.png", timeout=10)
    ck=s.cookies.get("session")
    p=ck.split(".")[0]; p+="="*(-len(p)%4)
    cid=json.loads(base64.urlsafe_b64decode(p))["captcha_id"]
    open("cap.png","wb").write(r.content)
    open("cap_session.txt","w").write(ck)
    print("captcha_id:", cid, "| cookie saved")

def trylogin(user,pw,cap):
    ck=open("cap_session.txt").read().strip()
    s=requests.Session(); s.cookies.set("session", ck)
    r=s.post(T+"/login", data={"username":user,"password":pw,"captcha":cap},
             timeout=10, allow_redirects=False)
    msg=re.search(r'class="alert[^"]*">([^<]*)', r.text)
    print(f"user={user!r} pw={pw!r} captcha={cap!r} -> {r.status_code} "
          f"{msg.group(1).strip() if msg else ''} loc={r.headers.get('Location')}")
    print("set-cookie:", r.headers.get("Set-Cookie","")[:120])
    return r

if __name__=="__main__":
    if len(sys.argv)==1: getcap()
    else: trylogin(*sys.argv[1:4])
