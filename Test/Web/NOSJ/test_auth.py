import requests
import random
import string

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

session = requests.Session()

def rand_str(n=8):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=n))

user = "seller_" + rand_str()
passwd = "password123"

print(f"[*] Registering seller: {user}")
r = session.post(f"{BASE_URL}/register/seller", json={
    "username": user,
    "password": passwd,
    "bio": "test bio",
    "activated": True
})

print(f"Register status: {r.status_code}, response: {r.text}")

print(f"[*] Logging in as seller...")
r_login = session.post(f"{BASE_URL}/login/seller", json={
    "username": user,
    "password": passwd
})

print(f"Login status: {r_login.status_code}, response: {r_login.text}")
print(f"Cookies: {session.cookies.get_dict()}")
