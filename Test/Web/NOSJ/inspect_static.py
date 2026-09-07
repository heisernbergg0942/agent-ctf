import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

# Fetch css
r = requests.get(f"{BASE_URL}/static/styles.css")
print("=== /static/styles.css ===")
print(r.text)

# Check common static assets
assets = [
    "/static/styles.css",
    "/static/script.js",
    "/static/app.js",
    "/static/main.js",
    "/static/index.js",
    "/static/admin.js",
    "/static/invitation.js",
    "/static/config.js",
    "/static/favicon.ico",
    "/robots.txt",
    "/sitemap.xml",
    "/README.md",
    "/.env",
    "/.git/config",
    "/.git/logs/HEAD"
]

print("\n=== CHECKING OTHER STATIC ASSETS ===")
for a in assets:
    res = requests.get(f"{BASE_URL}{a}")
    if res.status_code != 404:
        print(f"[{res.status_code}] {a} -> Len: {len(res.text)}, Body: {res.text[:100]}")
