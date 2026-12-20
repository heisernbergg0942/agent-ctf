import requests,urllib3,time,json
urllib3.disable_warnings()
B="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
s=requests.Session(); s.verify=False
import re
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj); s.cookies.set("tariff",m.group(1))
t0=time.time(); last_stat=0; anomalies=0; n=0
print("settlement probe start",flush=True)
while time.time()-t0<480:
    try:
        r=s.get(B+"/quote/testagent1",params={"zone":"0"},timeout=10)
        j=r.json() if r.status_code==200 else {}
    except Exception as e:
        j={}
    p=j.get("price"); lane=j.get("lane")
    n+=1
    if p is not None and p!=40:
        anomalies+=1
        print(f"  ANOMALY t={time.time()-t0:.1f} price={p} lane={lane} raw={j}",flush=True)
    if time.time()-last_stat>8:
        try:
            st=s.get(B+"/api/status",timeout=10).json()
            led=st.get("ledger",{}); now=st.get("now"); last=led.get("last")
            since=(now-last) if (now and last) else None
            print(f"t={time.time()-t0:5.1f} n={n} state={led.get('state')} since={since} lane={lane} price={p}",flush=True)
        except Exception as e:
            print("stat err",e,flush=True)
        last_stat=time.time()
    time.sleep(1.1)
print("done anomalies",anomalies,flush=True)
