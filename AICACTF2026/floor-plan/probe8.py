import re, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def show(src, drylist=None):
    r=s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20)
    try: d=r.json()
    except: d={"error":r.text[:100]}
    print("SRC:",src.replace("\n"," | "))
    if not d.get("ok"): print("   REJECT:",d.get("errors") or d.get("error"))
    else: print("   OK iv:",d["steps"][-1]["nodes"][-1]["iv"])
    if drylist:
      for dry in drylist:
        rr=s.post(BASE+"/api/rules/dryrun", json={"source":src,"inputs":dry}, timeout=20)
        try: j=rr.json()
        except: j=rr.text[:80]
        print("   DRY",dry,"->",j.get('result') if isinstance(j,dict) else j)
    print()
# negative divisor remainder
show("input a: 0..10\ninput b: -5..-3\nreturn a % b",[{"a":"9","b":"-5"},{"a":"10","b":"-4"},{"a":"8","b":"-3"},{"a":"7","b":"-4"}])
show("input a: 0..10\ninput b: -255..-1\nreturn a % b",[{"a":"10","b":"-255"},{"a":"254","b":"-255"}])
show("input a: -10..0\ninput b: -5..-3\nreturn a % b",[{"a":"-9","b":"-5"},{"a":"-10","b":"-4"}])
show("input a: 0..10\ninput b: 3..5\nreturn a % b",[{"a":"9","b":"5"}])
# negative divisor division
show("input a: 0..10\ninput b: -5..-3\nreturn a / b",[{"a":"10","b":"-3"},{"a":"9","b":"-4"},{"a":"10","b":"-5"}])
show("input a: -10..10\ninput b: -5..-3\nreturn a / b",[{"a":"9","b":"-4"},{"a":"-9","b":"-4"}])
# amplification test: verifier interval vs runtime for e = 127 + (a/b)*K with floor/trunc possibility
# choose a: -1..-1, b: 2..2 => trunc(-1/2)=0, floor=-1
show("input a: -1..-1\ninput b: 2..2\nreturn a / b",[{"a":"-1","b":"2"}])
show("input a: -7..-7\ninput b: 3..3\nreturn a / b",[{"a":"-7","b":"3"}])
show("input a: -1..-1\ninput b: 2..2\nreturn (a / b) * 1000 + 127",[{"a":"-1","b":"2"}])
