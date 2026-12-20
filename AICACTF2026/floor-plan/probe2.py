import re, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read()
m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))

def show(src, drylist=None):
    st=s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20)
    d=st.json()
    print("SRC:", src.replace("\n"," | "))
    if st.status_code!=200 or not d.get("ok"):
        print("   VERIFIER:", d.get("errors") or d.get("error")); 
    else:
        last=d["steps"][-1]["nodes"][-1]
        print("   VERIFIER ok iv:", last["iv"])
    if drylist:
        for dry in drylist:
            r=s.post(BASE+"/api/rules/dryrun", json={"source":src,"inputs":dry}, timeout=20)
            try: j=r.json()
            except: j=r.text[:120]
            print("   DRY", dry, "->", j)
    print()

# A: remainder with variable divisor
show("input a: 0..10\ninput b: 3..5\nreturn a % b", [{"a":"1","b":"5"},{"a":"2","b":"3"},{"a":"8","b":"5"},{"a":"9","b":"5"},{"a":"10","b":"3"}])
# B: remainder negative a, variable b
show("input a: -10..10\ninput b: 3..5\nreturn a % b", [{"a":"-9","b":"5"},{"a":"-10","b":"3"}])
# C: division variable divisor
show("input a: -10..10\ninput b: 3..5\nreturn a / b", [{"a":"-10","b":"3"},{"a":"10","b":"3"},{"a":"-10","b":"5"}])
# D: min/max
show("input a: -5..5\ninput b: 1..5\nreturn min(a,b)", [])
show("input a: 0..10\ninput b: 0..10\nreturn max(a-b, b-a)", [])
# E: if refinement
show("input a: -5..5\nreturn if a > 0 then a else 0 - a", [{"a":"-5"},{"a":"5"}])
# F: abs
show("input a: -2147483648..-2147483648\nreturn abs(a)", [])
show("input a: -2147483648..2147483647\nreturn abs(a)", [{"a":"-2147483648"}])
# G: division by variable that can be zero through if refinement
show("input a: -5..5\ninput b: -3..3\nreturn if b != 0 then a / b else 0", [{"a":"5","b":"2"}])
show("input a: -5..5\ninput b: -3..3\nreturn if b < 0 then a / b else if b > 0 then a / b else 0", [])
