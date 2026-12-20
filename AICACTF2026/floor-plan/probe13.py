import re, json, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
def reg(name):
    s=requests.Session(); s.verify=False
    r=s.post(BASE+"/api/register", json={"name":name}, timeout=20)
    out={"status":r.status_code}
    try: out["json"]=r.json()
    except: out["text"]=r.text[:200]
    # check me
    try:
        m=s.get(BASE+"/api/me", timeout=20).json().get("tenant",{})
        out["me"]={"name":m.get("name"),"slot":m.get("slot"),"secret":m.get("secret")}
    except Exception as e: out["me"]=str(e)
    return out
names=[
 "normalname",
 "A"*25, "A"*100,
 "with space",
 "with-dash",
 "x\ny", "x\ry",
 "x'); os.execute('id');--",
 "x\"..\"",
 "x\\y",
 "platform", "platform-staging",
 "room0", "__proto__", "constructor",
 "é"*20,
 "{{7*7}}",
 "a"*23+"b",
 "tape/../x",
]
for n in names:
    r=reg(n)
    print(f"name={n[:30]!r} -> status={r['status']} me={r.get('me')}")
