import re, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))

def ex(src):
    return s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20).json()
def dep(src,proof):
    r=s.post(BASE+"/api/rules/deploy", json={"source":src,"proof":proof}, timeout=20); return r.status_code, r.json()
def q(params):
    r=s.get(BASE+"/quote/testagent1", params=params, timeout=20)
    return r.status_code, r.text[:200]

src="input a: 0..10\nreturn a"
d=ex(src); print("explain:", d.get("ok"), d.get("proof"))
print("deploy:", dep(src,d["proof"]))
print("quote normal:", q([("a","5")]))
tests=[("a","5"),("a","10"),("a","11"),("a","15"),("a","100"),("a","-1"),("a","-5"),
       ("a","999999999999"),("a","9999999999999999999"),("a","abc"),("a",""),
       ("a","1e3"),("a","0x10"),("a"," 7"),("a","7 "),("a","+7"),("a","07"),("a","7.9"),
       ("a","1_0"),("a","--1"),("a","0b1010"),("a","NaN"),("a","inf"),("a","-inf"),
       ("a","5\n"),("a","\t5"),("a","٣")]
for k,v in tests:
    try: print(f"quote {k}={v!r} ->", q([(k,v)]))
    except Exception as e: print("err",e)
print("multi:", q([("a","5"),("a","99999")]))
print("multi2:", q([("a","99999"),("a","5")]))
