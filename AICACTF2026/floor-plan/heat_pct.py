import re, time, json, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def ex(src): return s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20).json()
def dep(src,p): return s.post(BASE+"/api/rules/deploy", json={"source":src,"proof":p}, timeout=20).json()
def me():
    return s.get(BASE+"/api/me", timeout=20).json()["tenant"]
def quote(x):
    try:
        r=s.get(BASE+"/quote/testagent1", params=[("x",str(x))], timeout=20)
        return r.json()
    except Exception as e: return {"err":str(e)}
def tval(i): return (40+17*i) % 256
SRC="input x: 0..4000\nreturn tbl[x % 128]"
d=ex(SRC); print("explain",d.get("ok"),(d.get("proof") or "")[:10],flush=True)
print("deploy",dep(SRC,d["proof"]),flush=True)
t0=time.time(); n=0; express=False
while time.time()-t0<200:
    quote(1+(n%3)); n+=1; time.sleep(0.115)
    if n%26==0:
        r=me().get("rule") or {}; lane=r.get("lane")
        print(f"t={time.time()-t0:6.1f} n={n} lane={lane} heat={r.get('heat')}/{r.get('heat_max')}",flush=True)
        if lane=="express":
            express=True
            print("=== EXPRESS ===",flush=True)
            for x in [0,1,5,100,126,127,128,129,200,255,256,300,511,512,1000,2000,4000,-1]:
                rr=quote(x); p=rr.get("price")
                exp=tval(x%128); diff = (p is not None and p!=exp)
                print(f"  x={x:6} price={p} correct={exp} {'<<<DIFF' if diff else ''} {rr}",flush=True)
                time.sleep(0.11)
            break
    if express: break
print("DONE",json.dumps(me().get("rule"),default=str)[:250],flush=True)
