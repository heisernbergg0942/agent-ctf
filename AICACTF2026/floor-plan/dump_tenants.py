import requests,urllib3,time,re,json,sys
urllib3.disable_warnings()
B="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
s=requests.Session(); s.verify=False
def get(path,params=None):
    for _ in range(8):
        try:
            r=s.get(B+path,params=params,timeout=12)
        except Exception:
            time.sleep(0.1); continue
        if r.status_code==429: time.sleep(0.13); continue
        return r
    return None
def q(tenant,params):
    r=get("/quote/"+tenant,params)
    if r is None: return None
    try: j=r.json()
    except: return None
    return j.get("price")
tenants=get("/api/tenants").json()["tenants"]
print("tenants:",len(tenants),flush=True)
allseq={}
for t in tenants:
    name=t["name"]; inputs=t.get("inputs") or []
    if not inputs: 
        continue
    # parse first input name: lo..hi
    m=re.match(r'([a-z0-9_]+):\s*(-?\d+)\.\.(-?\d+)', inputs[0])
    if not m: 
        continue
    iname,lo,hi=int(m.group(2)),int(m.group(3)),None
    iname=m.group(1); lo=int(m.group(2)); hi=int(m.group(3))
    if hi-lo>200: hi=lo+200
    params={}
    # fix other inputs at their lo
    for spec in inputs[1:]:
        mm=re.match(r'([a-z0-9_]+):\s*(-?\d+)',spec)
        if mm: params[mm.group(1)]=mm.group(2)
    seq=[]
    for v in range(lo,hi+1):
        p=q(name,{**params,iname:str(v)})
        seq.append(p)
        time.sleep(0.105)
    allseq[name]={"input":iname,"lo":lo,"prices":seq}
    ascii_try=bytes([x & 0xff for x in seq if isinstance(x,int)])
    printable=sum(32<=b<127 for b in ascii_try)
    txt="".join(chr(b) if 32<=b<127 else "." for b in ascii_try)
    print(f"{name:20} {iname}:{lo}..{hi} n={len(seq)} printable={printable}/{len(ascii_try)} | {txt[:80]}",flush=True)
    if any(k in txt for k in ["AICA","vault","flag","tk_live","night","key","CH3"]):
        print("   *** ASCII HIT:",txt,flush=True)
json.dump(allseq,open("tenants_dump.json","w"))
print("saved tenants_dump.json",flush=True)
