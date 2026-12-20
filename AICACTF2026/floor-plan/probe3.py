import re, json, hashlib, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read()
m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))

def ex(src):
    r=s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20); return r.json()
def dep(src, proof):
    r=s.post(BASE+"/api/rules/deploy", json={"source":src,"proof":proof}, timeout=20); return r.status_code, r.json()

valid="input a: 0..10\nreturn a + 5"
good=ex(valid)
print("valid explain ok:", good.get("ok"), "proof:", good.get("proof"))
print("deploy correct:", dep(valid, good["proof"]))
print("deploy wrongproof:", dep(valid, "deadbeef"))
inv="input a: 2000000000..2000000000\nreturn a + a"
print("invalid explain:", ex(inv).get("errors"), "proof:", ex(inv).get("proof"))
# try deploy invalid with its own sha of source string
for cand in [hashlib.sha256(inv.encode()).hexdigest(), hashlib.sha256((inv+"\n").encode()).hexdigest(), "0"*64]:
    print("deploy invalid cand:", cand[:12], dep(inv, cand))
# canonicalization: whitespace/comments
variants=[
 "input a: 0..10\nreturn a + 5",
 "input a: 0..10\n\n\nreturn a + 5   ",
 "# comment\ninput a: 0..10 # trailing\nreturn a+5",
 "input a:0..10\nreturn a+5",
 "  input a: 0..10\n  return a + 5  ",
]
for v in variants:
    d=ex(v); print("variant proof:", d.get("proof"), "ok:",d.get("ok"), repr(v[:40]))
