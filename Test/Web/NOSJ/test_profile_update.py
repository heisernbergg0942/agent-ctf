import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

# Create seller account
seller_user = "seller_upd_1"
seller_pass = "pass123"
requests.post(f"{BASE_URL}/register/seller", json={
    "username": seller_user,
    "password": seller_pass,
    "bio": "old bio",
    "activated": False
})

endpoints = [
    "/seller/update",
    "/seller/edit",
    "/seller/profile",
    "/seller/activate",
    "/seller/dashboard",
    "/user/update",
    "/user/profile",
    "/profile",
    "/account",
    "/settings"
]

methods = ["POST", "PUT", "PATCH"]

payloads = [
    {"username": seller_user, "activated": True},
    {"username": seller_user, "bio": "new bio", "activated": True},
    {"activated": True},
    {"is_activated": True},
    {"status": "activated"}
]

print("=== TESTING PROFILE UPDATE / ACTIVATION ENDPOINTS ===")
for ep in endpoints:
    for m in methods:
        for p in payloads:
            try:
                r = requests.request(m, f"{BASE_URL}{ep}", json=p, allow_redirects=False, timeout=3)
                if r.status_code != 404:
                    print(f"[{m}] {ep} with {p} -> Status: {r.status_code}, Body: {r.text[:100]}")
            except Exception:
                pass
