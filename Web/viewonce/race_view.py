import requests, threading

BASE = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

# fresh upload
with open("test.png", "rb") as f:
    r = requests.post(f"{BASE}/upload", files={"file": ("race.png", f, "image/png")})
data = r.json()
token = data["view_link"].split("/view/")[1]
print("token:", token)

results = []
lock = threading.Lock()

session = requests.Session()
adapter = requests.adapters.HTTPAdapter(pool_connections=50, pool_maxsize=50)
session.mount("http://", adapter)
session.mount("https://", adapter)

def hit():
    try:
        r = session.get(f"{BASE}/view/{token}", timeout=15)
        with lock:
            results.append((r.status_code, len(r.text), "already been viewed" in r.text, "One-Time View" in r.text))
    except Exception as e:
        with lock:
            results.append((f"EXC:{e}", 0, False, False))

threads = [threading.Thread(target=hit) for _ in range(10)]
for t in threads: t.start()
for t in threads: t.join()

success_count = sum(1 for r in results if r[3])
fail_count = sum(1 for r in results if r[2])
print(f"total requests: {len(results)}, succeeded (saw image page): {success_count}, failed (already viewed): {fail_count}")
for r in results:
    print(r)
