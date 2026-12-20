import re, time, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def ex(src): return s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20).json()
def dep(src,p): return s.post(BASE+"/api/rules/deploy", json={"source":src,"proof":p}, timeout=20).json()
def q(v):
    r=s.get(BASE+"/quote/testagent1", params=[("a",v)], timeout=20)
    time.sleep(0.13)
    return r.status_code, r.text[:160]

src="input a: 0..2147483647\nreturn a"
d=ex(src); print("explain",d.get("ok"),d.get("proof"))
print("deploy",dep(src,d["proof"]))
vals=["2147483647","2147483648","3000000000","4294967295","4294967296","999999999999","-1","-2147483648","-2147483649","-3000000000","-999999999999","0","0002147483647"]
for v in vals:
    print(f"a={v:>16} ->", q(v))
