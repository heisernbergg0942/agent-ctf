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
    if not d.get("ok"):
        print("   REJECT:",d.get("errors") or d.get("error"))
    else:
        print("   OK iv:",d["steps"][-1]["nodes"][-1]["iv"])
    if drylist:
      for dry in drylist:
        rr=s.post(BASE+"/api/rules/dryrun", json={"source":src,"inputs":dry}, timeout=20)
        try: j=rr.json()
        except: j=rr.text[:80]
        print("   DRY",dry,"->",j)
    print()

print("### shadow / redefine ###")
show("input a: 0..127\nlet a = 128\nreturn tbl[a]",[{"a":"5"}])
show("input a: 0..127\nlet b = 5\nlet a = 128\nreturn tbl[a]",[{"a":"5"}])
show("let a = 128\nreturn tbl[a]",[{}])
show("input a: 0..127\ninput a: 0..127\nreturn tbl[a]",[{"a":"5"}])
show("input tbl: 0..127\nreturn tbl[tbl]",[{"tbl":"5"}])
show("input min: 0..127\nreturn min(min, 1)",[{"min":"5"}])
show("input if: 0..127\nreturn if",[{"if":"5"}])
print("### keyword/name as let ###")
show("let tbl = 5\nreturn tbl")
show("let if = 5\nreturn if")
show("let min = 5\nreturn min + 1")
print("### bounds edge ###")
show("input a: 127..0\nreturn tbl[a]")
show("input a: 0..127\ninput b: 5..1\nreturn tbl[a]")
show("input a: 0..2147483647\ninput b: 0..2147483647\nreturn tbl[(a / (b + 1)) % 128]")
show("input a: -2147483648..-2147483648\nreturn tbl[0 - (a / -2147483648)]")
show("input a: 0..4294967295\nreturn tbl[a % 128]")
show("input a: 00..05\nreturn tbl[a]",[{"a":"3"}])
show("input a: +0..+5\nreturn tbl[a]")
show("input a: 0 .. 5\nreturn tbl[a]",[{"a":"3"}])
print("### use before def / order ###")
show("let b = a + 1\ninput a: 0..10\nreturn b")
show("return tbl[a]\ninput a: 0..127")
show("input a: 0..127\nreturn tbl[a]\nreturn 5")
