import re, requests, urllib3
urllib3.disable_warnings()
BASE="https://floor-plan-dabf93cbcbe1.136-85-90-197.sslip.io"
cj=open("/tmp/opencode/fp/cj.txt").read(); m=re.search(r'tariff\s+(\S+)', cj)
s=requests.Session(); s.verify=False; s.cookies.set("tariff", m.group(1))
def ex(src):
    r=s.post(BASE+"/api/rules/explain", json={"source":src}, timeout=20)
    try: d=r.json()
    except: return r.status_code,{"error":r.text[:100]}
    return r.status_code,d
def show(src, drylist=None):
    st,d=ex(src)
    print("SRC:",src.replace("\n"," | "))
    if not d.get("ok"):
        print("   REJECT:",d.get("errors") or d.get("error"))
    else:
        print("   OK iv:",d["steps"][-1]["nodes"][-1]["iv"], "proof", d["proof"][:10])
    if drylist:
      for dry in drylist:
        r=s.post(BASE+"/api/rules/dryrun", json={"source":src,"inputs":dry}, timeout=20)
        try: j=r.json()
        except: j=r.text[:100]
        print("   DRY",dry,"->",j)
    print()

print("###### boundary division ######")
show("input a: -2147483648..-2147483648\ninput b: -1..-1\nreturn a / b",[{"a":"-2147483648","b":"-1"}])
show("input a: -2147483648..-2147483648\ninput b: -1..-1\nreturn a % b",[{"a":"-2147483648","b":"-1"}])
show("input a: -2147483648..-2147483648\ninput b: -1..-1\nreturn a * b")
show("input a: -2147483648..2147483647\nreturn a / -1")
show("input a: 2147483647..2147483647\ninput b: -1..-1\nreturn a * b")
show("input a: -2147483648..2147483647\nreturn min(a, 2147483647)")
show("input a: -2147483648..2147483647\ninput b: -2147483648..2147483647\nreturn if a < b then a else b")

print("###### tbl index checks ######")
show("input a: -5..5\nreturn tbl[if a > 0 then 5 else 200]")
show("input a: -5..5\nreturn tbl[if a > 0 then 200 else 5]")
show("input a: 0..255\nreturn tbl[if a > 0 then 5 else 200]")
show("input a: 0..255\nreturn tbl[min(a,127)]",[{"a":"200"}])
show("input a: 0..255\ninput b: 0..255\nreturn tbl[max(a,b) % 128]")
show("input a: 0..255\nreturn tbl[a % 128]",[{"a":"200"}])
show("input a: -200..200\nreturn tbl[abs(a) % 128]",[{"a":"-200"}])
show("input a: 0..255\nreturn tbl[if a < 128 then a else a - 128]")
show("input a: 0..255\ninput b: 0..255\nreturn tbl[(a+b) % 128]")
show("input a: -2147483648..2147483647\nreturn tbl[a - a]")
show("input a: -2147483648..2147483647\nreturn tbl[(a / 2147483647) + 127]")
