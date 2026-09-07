import requests, time, subprocess, sys, re, os

BASE = "http://k23cb3ed9be5ca4145b79cab0f5dab33a.playat.flagyard.com"

def bot_alive():
    s = requests.Session()
    def req(method, url, **kw):
        for _ in range(6):
            try:
                return s.request(method, url, timeout=15, **kw)
            except Exception as e:
                time.sleep(2)
        return None
    req("GET", BASE + "/")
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

def wait_for_bot():
    print("waiting for bot to recover...", flush=True)
    for attempt in range(60):
        alive = bot_alive()
        print(f"check {attempt}: bot_alive={alive}", flush=True)
        if alive:
            print("BOT RECOVERED", flush=True)
            return True
        time.sleep(45)
    return False

def main():
    prefix = sys.argv[1]
    logpath = sys.argv[2] if len(sys.argv) > 2 else None
    for supercycle in range(100):
        if not wait_for_bot():
            print("giving up waiting for bot", flush=True)
            return
        proc = subprocess.Popen([sys.executable, "-u", "extract6.py", prefix], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            print(line, end="", flush=True)
            m = re.match(r"progress: '(.*)'", line)
            if m:
                prefix = m.group(1)
            if line.startswith("COMPLETE MATCH FOUND:"):
                proc.wait()
                print("ALL DONE:", prefix, flush=True)
                return
        proc.wait()
        print(f"supercycle {supercycle} ended, current prefix={prefix!r}, retrying after cooldown", flush=True)
        time.sleep(20)
    print("exhausted supercycles, final prefix:", repr(prefix), flush=True)

if __name__ == "__main__":
    main()
