import requests
import random
import string

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

def rand_str(n=6):
    return ''.join(random.choices(string.ascii_lowercase, k=n))

# 1. Buyer Flow
buyer_user = f"b_{rand_str()}"
buyer_pass = "pass123"

s_buyer = requests.Session()
r_reg_b = s_buyer.post(f"{BASE_URL}/register/buyer", json={"username": buyer_user, "password": buyer_pass})
print(f"[BUYER REG] Status: {r_reg_b.status_code}, Body: {r_reg_b.text}")

r_log_b = s_buyer.post(f"{BASE_URL}/login/buyer", json={"username": buyer_user, "password": buyer_pass})
print(f"[BUYER LOGIN] Status: {r_log_b.status_code}, Body: {r_log_b.text}, Cookies: {s_buyer.cookies.get_dict()}")

# 2. Seller Flow
seller_user = f"s_{rand_str()}"
seller_pass = "pass123"

s_seller = requests.Session()
r_reg_s = s_seller.post(f"{BASE_URL}/register/seller", json={
    "username": seller_user,
    "password": seller_pass,
    "bio": "my bio",
    "activated": False
})
print(f"[SELLER REG] Status: {r_reg_s.status_code}, Body: {r_reg_s.text}")

r_log_s = s_seller.post(f"{BASE_URL}/login/seller", json={"username": seller_user, "password": seller_pass})
print(f"[SELLER LOGIN] Status: {r_log_s.status_code}, Body: {r_log_s.text}, Cookies: {s_seller.cookies.get_dict()}")

# Check post-login endpoints for buyer
endpoints_to_check = [
    "/dashboard",
    "/profile",
    "/account",
    "/home",
    "/items",
    "/products",
    "/seller/dashboard",
    "/buyer/dashboard",
    "/admin",
    "/activate"
]

print("\n--- BUYER SESSION ENDPOINT CHECKS ---")
for ep in endpoints_to_check:
    r = s_buyer.get(f"{BASE_URL}{ep}", allow_redirects=False)
    print(f"GET {ep} -> Status: {r.status_code}, Location: {r.headers.get('Location')}, Len: {len(r.text)}")

print("\n--- SELLER SESSION ENDPOINT CHECKS ---")
for ep in endpoints_to_check:
    r = s_seller.get(f"{BASE_URL}{ep}", allow_redirects=False)
    print(f"GET {ep} -> Status: {r.status_code}, Location: {r.headers.get('Location')}, Len: {len(r.text)}")
