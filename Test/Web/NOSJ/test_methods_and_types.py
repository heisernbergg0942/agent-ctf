import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

endpoints = [
    "/register/seller",
    "/register/buyer",
    "/login/seller",
    "/login/buyer",
    "/buyer/invite",
    "/seller/dashboard"
]

methods = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]

print("=== TESTING HTTP METHODS ON ENDPOINTS ===")
for ep in endpoints:
    for m in methods:
        try:
            r = requests.request(m, f"{BASE_URL}{ep}", allow_redirects=False, timeout=3)
            if r.status_code != 405 and r.status_code != 404:
                print(f"[{m}] {ep} -> Status: {r.status_code}, Len: {len(r.text)}, Location: {r.headers.get('Location')}")
        except Exception:
            pass

print("\n=== TESTING CONTENT-TYPES ON /register/seller ===")
content_types = [
    ("application/x-www-form-urlencoded", "username=seller_form&password=pass&bio=bio&activated=true"),
    ("multipart/form-data", {"username": (None, "seller_multi"), "password": (None, "pass"), "bio": (None, "bio"), "activated": (None, "true")}),
    ("text/plain", '{"username": "seller_txt", "password": "pass", "bio": "bio", "activated": true}'),
    ("application/xml", "<root><username>seller_xml</username><password>pass</password><bio>bio</bio><activated>true</activated></root>"),
    ("application/yaml", "username: seller_yaml\npassword: pass\nbio: bio\nactivated: true\n")
]

for ct_name, payload in content_types:
    if isinstance(payload, dict):
        r = requests.post(f"{BASE_URL}/register/seller", files=payload)
    elif isinstance(payload, str):
        r = requests.post(f"{BASE_URL}/register/seller", data=payload, headers={"Content-Type": ct_name})
    print(f"Content-Type: {ct_name} -> Status: {r.status_code}, Response: {r.text[:120]}")
