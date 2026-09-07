import requests

BASE_URL = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

def check_route(path):
    url = BASE_URL + path
    try:
        r = requests.get(url, timeout=5)
        print(f"[{r.status_code}] GET {path} (Len: {len(r.text)})")
        if 'Server' in r.headers:
            print(f"  Server header: {r.headers['Server']}")
        return r
    except Exception as e:
        print(f"Error GET {path}: {e}")

routes = [
    "/",
    "/register/buyer",
    "/register/seller",
    "/login/buyer",
    "/login/seller",
    "/robots.txt",
    "/sitemap.xml",
    "/static/styles.css",
    "/static/js/main.js",
    "/admin",
    "/api",
    "/dashboard",
    "/flag",
    "/.git/HEAD",
    "/package.json"
]

print("--- Testing Routes ---")
for r in routes:
    check_route(r)
