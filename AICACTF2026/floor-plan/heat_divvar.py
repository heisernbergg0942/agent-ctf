import re, time, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def ex(src): return s.post(BASE+"/api/rules/explain",json={"source":src},timeout=15).json()
def dep(src,p): return s.post(BASE+"/api/rules/deploy",json={"source":src,"proof":p},timeout=15).json()
def me(): return s.get(BASE+"/api/me",timeout=15).json()["tenant"]
def q(a,b,mv):
    try:
        r=s.get(BASE+"/quote/testagent1",params={"a":str(a),"b":str(b),"m":str(mv)},timeout=15)
        return r.json()
    except Exception as e: return {"err":str(e)}
SRC="input a: -1..-1\ninput b: 2..5\ninput m: -2048..2048\nreturn tbl[(0 - (a / b)) * m]"
d=ex(SRC); print("explain",d.get("ok"),d.get("errors"),flush=True)
if not d.get("ok"): raise SystemExit
print("deploy",dep(SRC,d["proof"]).get("ok"),flush=True)
print("std b2:",q(-1,2,1000)," b3:",q(-1,3,1000),flush=True)
t0=time.time(); n=0
while time.time()-t0<230:
    q(-1,2,1); n+=1; time.sleep(0.115)
    if n%26==0:
        r=me().get("rule") or {}; lane=r.get("lane")
        print(f"t={time.time()-t0:6.1f} n={n} lane={lane} heat={r.get('heat')}/{r.get('heat_max')}",flush=True)
        if lane=="express":
            print("=== EXPRESS DIVVAR PROBES ===",flush=True)
            for b in [2,3,4,5]:
                for mv in [1,100,1000,2048]:
                    print(f"  b={b} m={mv:5} -> {q(-1,b,mv)}",flush=True)
                    time.sleep(0.11)
            break
print("DONE",flush=True)
