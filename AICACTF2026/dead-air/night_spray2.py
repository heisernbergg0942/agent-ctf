import requests, urllib3, time, re, sys
urllib3.disable_warnings()
B="https://dead-air-5e8d7014d60f.136-85-90-197.sslip.io"
s=requests.Session(); s.verify=False
DECOYS={"AICA{f4c70ry_d3f4ul75_0p3n_0nly_7h3_b4773ry_c0v3r}",
        "AICA{bl00p3r_r33l_574rr1ng_y0u_4nd_4_d3bu6_h34d3r}",
        "AICA{7h15_15_0nly_4_7357_c4rd_pl3453_574nd_by}"}
FLAG_RE=re.compile(r"AICA\{[^}]{1,200}\}")
def status():
    try:
        r=s.get(B+"/api/status",timeout=8)
        h=r.headers; j=r.json()
        t=h.get("X-Station-Time") or j.get("station_time")
        return j, h, t
    except Exception as e:
        return {}, {}, None
def play(code):
    for _ in range(6):
        try: r=s.post(B+"/api/play",json={"code":code},timeout=8)
        except: time.sleep(0.05); continue
        if r.status_code==429: time.sleep(0.14); continue
        try: return r.json()
        except: return {}
    return {}
def get(path):
    try: return s.get(B+path,timeout=8).text
    except: return ""
def newflags(txt):
    return [f for f in FLAG_RE.findall(txt or "") if f not in DECOYS]
# wait for night
print("waiting for night...",flush=True)
while True:
    j,h,t=status()
    if j.get("shift")=="night operator":
        print("NIGHT",t,flush=True); break
    time.sleep(1.0)
tried=set(); hit=[]; t0=time.time(); last_ident=None
while elapsed_hint:=True:
    j,h,t=status()
    if not t: time.sleep(0.5); continue
    if j.get("shift")!="night operator":
        print("day again; stop",t,flush=True); break
    hh,mm,ss=t.split(":"); H,M,S=int(hh),int(mm),int(ss)
    # build variants for current minute and neighbors
    cands=[]
    for dm in (-1,0,1):
        m=(M+dm)%60; h=(H+(1 if M+dm>=60 else (-1 if M+dm<0 else 0)))%24
        hm=f"{h:02d}{m:02d}"; hms=f"{hm}{S:02d}"
        cands += [hm, hms, f"{h:02d}:{m:02d}", f"{h:02d}:{m:02d}:{S:02d}"]
        for pre in ["CH3-","CH3"]:
            for suf in ["","-RESET","RESET","-PLAY","-VAULT","-DECK","-NIGHT","-OLD","-TAPE","-KEY","-AIR","-CH3","-1989","-36"]:
                cands.append(f"{pre}{hm}{suf}")
                cands.append(f"{pre}{hms}{suf}")
    # program names
    cands += ["AFTERHOURS","AFTER-HOURS","AFTER HOURS","TESTCARD","TEST-CARD","TEST CARD",
              "AREYOUSTILLWATCHING","ARE-YOU-STILL-WATCHING","STILLWATCHING","STATIONIDENT","STATION-IDENT"]
    seen_now=set()
    for c in cands:
        if c in seen_now: continue
        seen_now.add(c)
        key=(c, f"{H:02d}{M:02d}") if len(c)<=40 else c
        jj=play(c)
        scr=jj.get("screen"); sig=jj.get("signal")
        if (sig and jj.get("tape") not in DECOYS) or (scr and scr not in ("NO SIGNAL","FACTORY RESET","BLOOPER REEL")):
            if not (scr=="TRACKING ERROR" and not sig):
                print("HIT",repr(c),jj,flush=True); hit.append((c,jj))
        for f in newflags(str(jj)): print("FLAGLIKE",f,flush=True); hit.append((c,f))
        time.sleep(0.1)
    # 00:00-00:30 ident check
    if H==0 and M<30:
        for p in ["/","/guide","/tapes/000","/api/status"]:
            txt=get(p)
            fs=newflags(txt)
            if fs: print("IDENT FLAG",p,fs,flush=True); hit.append((p,fs))
            if p=="/tapes/000":
                m2=re.search(r'ident:\s*<code>([^<]*)</code>',txt)
                if m2 and m2.group(1)!=last_ident:
                    last_ident=m2.group(1); print("IDENT CHANGED",m2.group(1),flush=True)
    if hit: break
    time.sleep(0.05)
print("DONE night spray, hits:",hit[:5],flush=True)
