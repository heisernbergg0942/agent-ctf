import re, time, json, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def ex(src): return s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20).json()
def dep(src,p): return s.post(BASE+"/api/rules/deploy", json={"source":src,"proof":p}, timeout=20).json()
def me():
    r=s.get(BASE+"/api/me", timeout=20); return r.json()
def status(): return s.get(BASE+"/api/status", timeout=20).json()
def quote(x):
    r=s.get(BASE+"/quote/testagent1", params=[("x",str(x))], timeout=20)
    try: return r.json()
    except: return {"status":r.status_code,"text":r.text[:120]}

src="input x: 0..4000\nreturn tbl[x % 128]"
d=ex(src); print("explain ok",d.get("ok"),"proof",(d.get("proof") or "")[:12])
print("deploy",dep(src,d["proof"]))
print("ME rule fields:", json.dumps(me()["tenant"].get("rule"), default=str)[:400])
print("status sweep:", status().get("sweep"))

# warm up: 9 quotes/sec with x in small values
t0=time.time(); n=0
try:
    while time.time()-t0 < 40:
        quote(5 + (n%3))
        n+=1
        time.sleep(0.115)
        if n%30==0:
            t=me()["tenant"]; r=t.get("rule") or {}
            print(f"t={time.time()-t0:5.1f} n={n} lane={r.get('lane')} heat={r.get('heat')}/{r.get('heat_max')} win={r.get('window_quotes')} settle={r.get('settle_quotes')}")
except Exception as e:
    print("loop err",e)
t=me()["tenant"]; print("FINAL rule:", json.dumps(t.get("rule"), default=str)[:500])
print("quote x=5:", quote(5))
print("quote x=1000:", quote(1000))
print("quote x=3999:", quote(3999))
