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
show("return 1 + if 1 < 2 then 100 else 0")
show("return if 1 < 2 then 100 else 0 + 5")
show("return if 1 < 2 then 100 else 0 * 10")
show("return if 1 < 2 then 2 else 3 + 4")
show("return if 1 < 2 then 5 else 200")
show("return 1 + if 1 < 2 then 5 else 200")
show("return (1 + if 1 < 2 then 5 else 200)")
show("return if 1 < 2 then (5) else (200)")
show("return tbl[if 1 < 2 then 5 else 200]")
show("return (if 1 < 2 then 5 else 200) * 1")
show("return 1 * if 1 < 2 then 5 else 200")
show("return if 1 < 2 then 5 else 200 + 1000")
