import json, time, websocket, requests, sys

CDP = "http://127.0.0.1:9333"
url = sys.argv[1]
wait = float(sys.argv[2]) if len(sys.argv) > 2 else 4

r = requests.put(f"{CDP}/json/new?about:blank")
info = r.json()
ws = websocket.create_connection(info["webSocketDebuggerUrl"], timeout=10)
mid = 0
def send(method, params=None):
    global mid
    mid += 1
    ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
    return mid

send("Network.enable")
send("Runtime.enable")
send("Page.enable")
send("Log.enable")
send("Page.navigate", {"url": url})

start = time.time()
reqs = []
logs = []
while time.time() - start < wait:
    ws.settimeout(0.5)
    try:
        raw = ws.recv()
    except Exception:
        continue
    d = json.loads(raw)
    m = d.get("method")
    if m == "Network.requestWillBeSent":
        reqs.append(d["params"]["request"]["url"])
    elif m == "Log.entryAdded":
        e = d["params"]["entry"]
        logs.append(f"{e.get('level')}: {e.get('text')}")
    elif m == "Runtime.consoleAPICalled":
        args = [a.get("value") or a.get("description") for a in d["params"].get("args", [])]
        logs.append(f"console.{d['params'].get('type')}: {args}")

for rq in reqs:
    print("[req]", rq)
for lg in logs:
    print("[log]", lg)

tid = send("Runtime.evaluate", {"expression": "document.title"})
end = time.time() + 3
title = None
while time.time() < end:
    ws.settimeout(1)
    try:
        raw = ws.recv()
    except Exception:
        break
    d = json.loads(raw)
    if d.get("id") == tid:
        title = d.get("result", {}).get("result", {}).get("value")
        break
print("TITLE:", title)
ws.close()
