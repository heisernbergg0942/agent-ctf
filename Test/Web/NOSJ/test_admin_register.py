import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

# 1. Register buyer with username admin
r_reg = requests.post(f"{BASE_URL}/register/buyer", json={"username": "admin", "password": "password123"})
print(f"Register buyer 'admin': Status {r_reg.status_code}, Body: {r_reg.text[:100]}")

# 2. Login buyer admin
s = requests.Session()
r_log = s.post(f"{BASE_URL}/login/buyer", json={"username": "admin", "password": "password123"})
print(f"Login buyer 'admin': Status {r_log.status_code}, Body: {r_log.text[:100]}, Cookies: {s.cookies.get_dict()}")

# 3. Register seller with username admin
r_reg_s = requests.post(f"{BASE_URL}/register/seller", json={
    "username": "admin",
    "password": "password123",
    "bio": "admin seller",
    "activated": False
})
print(f"Register seller 'admin': Status {r_reg_s.status_code}, Body: {r_reg_s.text[:100]}")
