import requests,urllib3,time,re,sys
urllib3.disable_warnings()
B="https://dead-air-1380c88a7cf6.136-85-90-197.sslip.io"
s=requests.Session(); s.verify=False
DEC={"AICA{f4c70ry_d3f4ul75_0p3n_0nly_7h3_b4773ry_c0v3r}","AICA{bl00p3r_r33l_574rr1ng_y0u_4nd_4_d3bu6_h34d3r}","AICA{7h15_15_0nly_4_7357_c4rd_pl3453_574nd_by}"}
FLAG=re.compile(r'AICA\{[^}]*\}')
def status():
    try: return s.get(B+"/api/status",timeout=8).json()
    except Exception: return {}
def secs(t):
    h,m,ss=t.split(":"); return int(h)*3600+int(m)*60+int(ss)
last=None
print("ident watch start",flush=True)
while True:
    st=status()
    if not st: time.sleep(5); continue
    t=st.get("station_time")
    if not t: time.sleep(5); continue
    ssec=secs(t)
    # in 23:55..00:35 window (crossing midnight)
    win = (ssec>=23*3600+55*60) or (ssec<=35*60)
    if win:
        txt=""
        try: txt=s.get(B+"/tapes/000",timeout=8).text
        except Exception: pass
        for f in FLAG.findall(txt):
            if f not in DEC:
                print("NEW IDENT FLAG",f,"at",t,flush=True)
        m=re.search(r'ident:\s*<code>([^<]*)</code>',txt)
        ident=m.group(1) if m else None
        if ident!=last:
            print("IDENT",t,repr(ident),flush=True); last=ident
        try:
            home=s.get(B+"/",timeout=8).text
            for f in FLAG.findall(home):
                if f not in DEC: print("HOME FLAG",f,"at",t,flush=True)
        except Exception: pass
        time.sleep(0.7)
    else:
        time.sleep(2)
