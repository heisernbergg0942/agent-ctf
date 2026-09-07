import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

wordlist = [
    "activate", "activation", "seller/activate", "buyer/activate", "user/activate", "api/activate",
    "dashboard", "seller/dashboard", "buyer/dashboard", "admin/dashboard",
    "seller/products", "seller/items", "seller/add", "seller/upload", "seller/profile",
    "buyer/orders", "buyer/cart", "buyer/checkout",
    "invite", "invitation", "buyer/invite", "seller/invite", "admin/invite",
    "users", "user", "sellers", "buyers", "items", "products", "orders",
    "flag", "flags", "admin", "debug", "console", "config", "env", "status"
]

print("=== FUZZING ROUTES WITHOUT AUTH ===")
for word in wordlist:
    url = f"{BASE_URL}/{word}"
    r = requests.get(url, allow_redirects=False)
    if r.status_code != 404:
        print(f"[{r.status_code}] GET /{word} -> Location: {r.headers.get('Location')}, Len: {len(r.text)}")
