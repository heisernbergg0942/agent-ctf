import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

# Test login for raw3
s = requests.Session()
r_log = s.post(f"{BASE_URL}/login/seller", json={"username": "raw3", "password": "pass"})

print(f"[RAW3 SELLER LOGIN] Status: {r_log.status_code}, Body: {r_log.text}")
print(f"Cookies: {s.cookies.get_dict()}")
