import json, sys, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
COOKIE=open("/tmp/opencode/fp/cj.txt").read()
import re
m=re.search(r'tariff\s+(\S+)', COOKIE)
s=requests.Session(); s.verify=False
s.cookies.set("tariff", m.group(1))

def explain(src):
    r=s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20)
    return r.status_code, r.json()

def show(src, dry=None):
    st,d=explain(src)
    print("SRC:", src.replace("\n"," | "))
    if st!=200 or not d.get("ok"):
        print("  ->", st, "ERR", d.get("errors") or d.get("error"))
        return
    for sstep in d.get("steps",[]):
        nodes=sstep["nodes"]
        last=nodes[-1]
        print("  ", sstep["stmt"], "=>", last["iv"])
    if dry is not None:
        r=s.post(BASE+"/api/rules/dryrun", json={"source":src,"inputs":dry}, timeout=20)
        try: print("   DRY", dry, "->", r.status_code, r.json())
        except: print("   DRY", r.status_code, r.text[:200])

tests = [
 "return 2147483647 + 1",
 "input a: 2000000000..2000000000\nreturn a + a",
 "input a: 0..2147483647\nreturn a + a",
 "input a: -2147483648..2147483647\nreturn -a",
 "return -(-2147483648)",
 "return abs(-2147483648)",
 "return 2147483647 * 2",
 "input a: 1073741824..1073741824\nreturn a * 2",
 "input a: -10..10\nreturn a % 3",
 "input a: -10..10\nreturn a / 3",
 "input a: -2147483648..2147483647\nreturn tbl[a]",
 "input a: 0..2147483647\nreturn tbl[a % 128]",
 "input a: 0..2147483647\nreturn tbl[abs(a) % 128]",
]
for t in tests:
    show(t)
