import requests, time, subprocess, sys

BASE = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"
s = requests.Session()

def req(method, url, **kw):
    for _ in range(6):
        try:
            return s.request(method, url, timeout=15, **kw)
        except Exception as e:
            print("retry", e, flush=True)
            time.sleep(2)
    return None

req("GET", BASE + "/")

def bot_alive():
    r = req("POST", BASE + "/post", data={"title": "p", "body": "p"}, allow_redirects=False)
    if r is None:
        return False
    nid = int(r.headers["Location"].rsplit("/", 1)[-1])
    req("POST", BASE + "/report", data={"id": nid})
    time.sleep(3)
    r2 = req("GET", f"{BASE}/post/{nid}/views")
    if r2 is None:
        return False
    try:
        data = r2.json()
    except Exception:
        return False
    return len(data) > 0

PREFIX = "BHFlagY{516f895cf5b251"

print("waiting for bot to recover...", flush=True)
for attempt in range(40):
    alive = bot_alive()
    print(f"check {attempt}: bot_alive={alive}", flush=True)
    if alive:
        print("BOT RECOVERED, resuming extraction", flush=True)
        break
    time.sleep(60)
else:
    print("bot did not recover in time, giving up", flush=True)
    sys.exit(1)

subprocess.run([sys.executable, "-u", "extract6.py", PREFIX])
