import re, time, json, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def me(): return s.get(BASE+"/api/me", timeout=20).json()["tenant"]
def quote(k):
    try:
        r=s.get(BASE+"/quote/testagent1", params={"k":str(k)}, timeout=20)
        return r.json()
    except Exception as e: return {"err":str(e)}
def tval(i): return (40+17*i) % 256
# ensure deployed rule is ours
src=me().get("rule",{}).get("source","")
print("current source:",repr(src),flush=True)
t0=time.time(); n=0; express=False
while time.time()-t0<220:
    quote(n%3); n+=1; time.sleep(0.115)
    if n%26==0:
        r=me().get("rule") or {}; lane=r.get("lane")
        print(f"t={time.time()-t0:6.1f} n={n} lane={lane} heat={r.get('heat')}/{r.get('heat_max')}",flush=True)
        if lane=="express":
            express=True
            print("=== EXPRESS: probing k ===",flush=True)
            dump={}
            for k in list(range(0,140))+[140,150,160,170,180,190,200,220,250,255,256,300,400,500,512,600,700,800,900,1000,1200,1500,2000,2500,3000,3500,4000,4095]:
                rr=quote(k); p=rr.get("price")
                dump[k]= p if isinstance(p,int) else rr
                if isinstance(p,int):
                    mark = "" if p==tval(k) else (" <-- tbl[k]" if k<128 else "")
                    print(f"  k={k:5} price={p} tbl[k]={tval(k)} exp_std=40 {mark} {'' if p==40 else 'DIFF'}",flush=True)
                else:
                    print(f"  k={k:5} {rr}",flush=True)
                time.sleep(0.11)
            open("express_dump.json","w").write(json.dumps(dump))
            break
print("DONE lane:",(me().get("rule") or {}).get("lane"),flush=True)
