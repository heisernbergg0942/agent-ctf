import requests,urllib3,time,json
urllib3.disable_warnings()
B="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
s=requests.Session(); s.verify=False
def status():
    try: return s.get(B+"/api/status",timeout=10).json()
    except: return {}
def q(tenant,z):
    for _ in range(4):
        try:
            r=s.get(f"{B}/quote/{tenant}",params={"zone":str(z)},timeout=10)
            if r.status_code==429: time.sleep(0.12); continue
            j=r.json(); return j.get("price")
        except: time.sleep(0.05)
    return None
base=None
seen_sets=set()
def dump(tag):
    vals=[]
    for z in range(0,96):
        vals.append(q("platform",z)); time.sleep(0.105)
    b=bytes([v for v in vals if isinstance(v,int)])
    print(f"[{tag}] {time.strftime('%H:%M:%S')} plat0..95 = {b!r}",flush=True)
    return b
# baseline idle
st=status(); print("start",st.get("now"),st.get("ledger"),flush=True)
last_dump=0; t0=time.time()
while time.time()-t0 < 420:
    st=status(); now=st.get("now"); led=st.get("ledger",{})
    last=led.get("last"); nxt=led.get("next")
    settling = (last is not None) and (now is not None) and (0 <= now-last < 62)
    if settling and time.time()-last_dump > 18:
        dump(f"SETTLE since={now-last:.0f}"); last_dump=time.time()
    elif (not settling) and time.time()-last_dump > 40:
        dump(f"idle now-last={None if last is None else round((now or 0)-last)}"); last_dump=time.time()
    time.sleep(0.7)
print("monitor done",flush=True)
