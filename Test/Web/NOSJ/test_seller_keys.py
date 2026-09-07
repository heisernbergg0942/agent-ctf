import requests
import json

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

# 1. Test key variations for activated
key_variations = [
    "activated",
    "Activated",
    "ACTIVATED",
    "activated\x00",
    "activated ",
    "activated\n",
    "activated\t",
    " activated",
    "activated[]",
    "activated[0]",
    "activated.true",
    "seller.activated",
    "user.activated",
    "is_activated",
    "is_active",
    "active"
]

print("=== TESTING KEY VARIATIONS FOR SELLER REGISTER ===")
for k in key_variations:
    payload = {
        "username": f"user_{k.strip()}",
        "password": "password123",
        "bio": "test bio",
        "activated": False,
        k: True
    }
    r = requests.post(f"{BASE_URL}/register/seller", json=payload)
    print(f"Key: {repr(k)} -> Status: {r.status_code}, Response: {r.text}")

# 2. Test sending duplicate keys or raw JSON strings
print("\n=== TESTING RAW JSON PAYLOADS ===")
raw_payloads = [
    '{"username": "raw1", "password": "pass", "bio": "bio", "activated": false, "activated": true}',
    '{"username": "raw2", "password": "pass", "bio": "bio", "ACTIVATED": true}',
    '{"username": "raw3", "password": "pass", "bio": "bio", "activated": true, "activated": false}',
    '{"username": "raw4", "password": "pass", "bio": "bio", "activated": False}', # invalid json
    '{"username": "raw5", "password": "pass", "bio": "bio", "activated": true}',
]

headers = {"Content-Type": "application/json"}
for raw in raw_payloads:
    r = requests.post(f"{BASE_URL}/register/seller", data=raw, headers=headers)
    print(f"Raw: {raw} -> Status: {r.status_code}, Response: {r.text}")
