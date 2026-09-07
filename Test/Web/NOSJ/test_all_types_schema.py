import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

test_values = [
    # Strings
    "true", "false", "1", "0", "yes", "no", "on", "off", "True", "False", "",
    # Numbers
    1, 0, 1.0, 0.0, -1, 2,
    # Null
    None,
    # Lists
    [], [True], [False], [1], ["true"],
    # Objects
    {}, {"$ne": False}, {"$gt": ""}, {"value": True}
]

print("=== TESTING ALL TYPES FOR 'activated' IN SELLER REGISTRATION ===")
for v in test_values:
    payload = {
        "username": f"user_v_{hash(str(v)) & 0xffff}",
        "password": "pass",
        "bio": "bio",
        "activated": v
    }
    r = requests.post(f"{BASE_URL}/register/seller", json=payload)
    print(f"activated = {repr(v):<20} -> Status: {r.status_code}, Body: {r.text[:100]}")
