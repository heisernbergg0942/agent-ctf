import requests
import random
import string

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

endpoints = [
    ("/register/buyer", {"username": 123, "password": 123}),
    ("/register/buyer", {"extra_field": 123}),
    ("/register/seller", {"username": 123, "password": 123, "bio": 123, "activated": 123}),
    ("/register/seller", {"extra_field": 123}),
    ("/login/buyer", {"username": 123, "password": 123}),
    ("/login/seller", {"username": 123, "password": 123}),
]

print("=== TRIGGERING JSON SCHEMA ERRORS FOR PUBLIC ENDPOINTS ===")
for ep, payload in endpoints:
    r = requests.post(f"{BASE_URL}{ep}", json=payload)
    print(f"POST {ep} with {payload} -> Status: {r.status_code}, Response: {r.text}")

# Buyer invite check with buyer session
buyer_user = f"b_{''.join(random.choices(string.ascii_lowercase, k=6))}"
buyer_pass = "pass123"

s = requests.Session()
s.post(f"{BASE_URL}/register/buyer", json={"username": buyer_user, "password": buyer_pass})
s.post(f"{BASE_URL}/login/buyer", json={"username": buyer_user, "password": buyer_pass})

invite_payloads = [
    {"invitation": 123},
    {"invitation": [123]},
    {"invitation": {"$ne": "a"}},
    {"code": "123"},
    {"extra_field": 123}
]

print("\n=== TRIGGERING JSON SCHEMA ERRORS FOR /buyer/invite ===")
for p in invite_payloads:
    r = s.post(f"{BASE_URL}/buyer/invite", json=p)
    print(f"POST /buyer/invite with {p} -> Status: {r.status_code}, Response: {r.text}")
