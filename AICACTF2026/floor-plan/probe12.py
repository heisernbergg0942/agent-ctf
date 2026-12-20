import re, json, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def me():
    r=s.get(BASE+"/api/me", timeout=20); return r.json().get("tenant",{})
def put(obj):
    r=s.put(BASE+"/api/me/settings", json={"settings":obj}, timeout=20)
    try: return r.status_code, r.json()
    except: return r.status_code, r.text[:150]
def snap():
    t=me(); return {"slot":t.get("slot"),"secret":t.get("secret"),"settings":t.get("settings"),"table":t.get("table",[])[:8],"name":t.get("name")}
print("start:",json.dumps(snap()))
for k in [32,33,40,64,100,200,1000]:
    obj={"x":"A"*(k-8)}
    st,j=put(obj)
    print(f"\nlen~{k} -> {st} {str(j)[:120]}")
    print("  snap:",json.dumps({kk:(vv[:8] if kk=='table' else vv) for kk,vv in snap().items()})[:300])
# multibyte to exceed bytes
put({"x":"é"*20})
print("\nmultibyte snap:",json.dumps({kk:(vv[:8] if kk=='table' else vv) for kk,vv in snap().items()})[:300])
