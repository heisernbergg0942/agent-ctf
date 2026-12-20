#!/usr/bin/env python3
import json
import requests

LEAK = 0x7f25650c3ac8  # main_arena + 0x60 (unsorted bin head)

candidates = []
queries = [
    {"symbols": {"main_arena": hex(LEAK - 0x60)}},
    {"symbols": {"main_arena": hex(LEAK)}},
    {"symbols": {"__malloc_hook": hex(LEAK - 0x60)}},
    {"symbols": {"_IO_2_1_stdout_": hex(LEAK - 0x60)}},
]
for q in queries:
    try:
        r = requests.post("https://libc.rip/api/find", json=q, timeout=30)
        print("QUERY", q, "->", r.status_code)
        print(r.text[:2000])
        try:
            js = r.json()
            if js:
                candidates.extend(js)
        except Exception:
            pass
    except Exception as e:
        print("ERR", q, e)

# dedupe by id
seen = set()
for c in candidates:
    cid = c.get("id")
    if cid in seen:
        continue
    seen.add(cid)
    print(json.dumps(c))
