import re, time, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def ex(src): return s.post(BASE+"/api/rules/explain",json={"source":src},timeout=15).json()
def dep(src,p): return s.post(BASE+"/api/rules/deploy",json={"source":src,"proof":p},timeout=15).json()
def me(): return s.get(BASE+"/api/me",timeout=15).json()["tenant"]
def q(a,m):
    try:
        r=s.get(BASE+"/quote/testagent1",params={"a":str(a),"m":str(m)},timeout=15)
        return r.json()
    except Exception as e: return {"err":str(e)}
SRC="input a: -3..-1\ninput m: 0..63\nreturn tbl[((a % 2) + 1) * m]"
d=ex(SRC); print("explain",d.get("ok"),d.get("errors"),flush=True)
if not d.get("ok"): raise SystemExit
print("deploy",dep(SRC,d["proof"]).get("ok"),flush=True)
print("std a=-1 m=63:",q(-1,63),"| a=-2 m=63:",q(-2,63),flush=True)
t0=time.time(); n=0; express=False
while time.time()-t0<230:
    q(-1,1); n+=1; time.sleep(0.115)
    if n%26==0:
        r=me().get("rule") or {}; lane=r.get("lane")
        print(f"t={time.time()-t0:6.1f} n={n} lane={lane} heat={r.get('heat')}/{r.get('heat_max')}",flush=True)
        if lane=="express":
            express=True
            print("=== EXPRESS % PROBES ===",flush=True)
            for a,m in [(-1,1),(-1,10),(-2,10),(-3,10),(-1,63),(-2,63),(-3,63),(0,63)]:
                rr=q(a,m); p=rr.get("price")
                # C-semantics expected index
                cdiv=(abs(a)//abs(2))*(-1 if (a<0)!=(2<0) else 1)
                cmod=a-cdiv*2
                exp_c=((cmod+1)*m)
                floor_mod = a - (a//2)*2   # python floored
                exp_floor=((floor_mod+1)*m)
                print(f"  a={a} m={m:2} -> price={p} Cidx={exp_c} FLidx={exp_floor} {rr}",flush=True)
                time.sleep(0.11)
            break
print("DONE",flush=True)
