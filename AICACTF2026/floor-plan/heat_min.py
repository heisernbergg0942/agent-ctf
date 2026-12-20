import re, time, json, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))

def ex(src): return s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20).json()
def dep(src,p): return s.post(BASE+"/api/rules/deploy", json={"source":src,"proof":p}, timeout=20).json()
def me():
    r=s.get(BASE+"/api/me", timeout=20); return r.json()["tenant"]
def status(): return s.get(BASE+"/api/status", timeout=20).json()
def quote(x):
    r=s.get(BASE+"/quote/testagent1", params=[("x",str(x))], timeout=20)
    try: return r.json()
    except: return {"status":r.status_code,"text":r.text[:120]}

# table pattern is (40+17*i) mod 256
def tval(i): return (40+17*i) % 256

SRC = "input x: -4000..4000\nreturn tbl[min(abs(x), 127)]"
d=ex(SRC)
print("explain",d.get("ok"),(d.get("proof") or "")[:12], "iv", d.get("steps",[{}])[-1].get("nodes",[{}])[-1].get("iv"), flush=True)
print("deploy",dep(SRC,d["proof"]), flush=True)
print("start me:", json.dumps(me().get("rule"), default=str)[:300], flush=True)

t0=time.time(); n=0; express_seen=False
while time.time()-t0 < 300:
    try:
        quote(1 + (n % 3))
    except Exception as e:
        print("qerr",e,flush=True)
    n+=1
    time.sleep(0.115)
    if n % 26 == 0:
        t=me(); r=t.get("rule") or {}
        lane=r.get("lane")
        print(f"t={time.time()-t0:6.1f} n={n} lane={lane} heat={r.get('heat')}/{r.get('heat_max')} win={r.get('window_quotes')} settle={r.get('settle_quotes')}", flush=True)
        if lane=="express":
            if not express_seen:
                express_seen=True
                print("=== EXPRESS REACHED ===", flush=True)
                # quick probes
                for x in [0,1,5,126,127,128,129,200,255,256,511,1000,2000,3999,4000,-1,-200,-3999]:
                    r=quote(x)
                    price=r.get("price") if isinstance(r,dict) else None
                    exp=tval(min(abs(x),127))
                    print(f"   probe x={x:6} price={price} expected(correct)={exp} {'<<< DIFF' if price is not None and price!=exp else ''} raw={r}", flush=True)
                # keep going a bit then stop
                time.sleep(2)
            # continue heating to stay express; stop after a while
    if express_seen and time.time()-t0 > 240:
        break
print("DONE final:", json.dumps(me().get("rule"), default=str)[:400], flush=True)
