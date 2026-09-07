import json, time, websocket, requests, sys

CDP = "http://127.0.0.1:9333"
url = sys.argv[1] if len(sys.argv) > 1 else open('/tmp/lumen_test_url.txt').read().strip()

# create a new tab
r = requests.put(f"{CDP}/json/new?about:blank")
info = r.json()
ws_url = info["webSocketDebuggerUrl"]

ws = websocket.create_connection(ws_url, timeout=10)

msg_id = 0
def send(method, params=None):
    global msg_id
    msg_id += 1
    ws.send(json.dumps({"id": msg_id, "method": method, "params": params or {}}))
    return msg_id

send("Page.enable")
send("Runtime.enable")
send("Log.enable")
send("Network.enable")
nav_id = send("Page.navigate", {"url": url})

events = []
start = time.time()
while time.time() - start < 8:
    ws.settimeout(1)
    try:
        raw = ws.recv()
    except Exception:
        continue
    try:
        data = json.loads(raw)
    except Exception:
        continue
    method = data.get("method")
    if method in ("Runtime.consoleAPICalled", "Log.entryAdded", "Runtime.exceptionThrown", "Page.javascriptDialogOpening"):
        events.append(data)

for e in events:
    m = e.get("method")
    p = e.get("params", {})
    if m == "Runtime.consoleAPICalled":
        args = [a.get("value") or a.get("description") for a in p.get("args", [])]
        print("[console]", p.get("type"), args)
    elif m == "Log.entryAdded":
        entry = p.get("entry", {})
        print("[log]", entry.get("level"), entry.get("source"), entry.get("text"))
    elif m == "Runtime.exceptionThrown":
        print("[exception]", p.get("exceptionDetails", {}).get("text"), p.get("exceptionDetails", {}).get("exception", {}).get("description"))

# also fetch title via Runtime.evaluate
tid = send("Runtime.evaluate", {"expression": "document.title"})
time.sleep(0.5)
while True:
    ws.settimeout(2)
    try:
        raw = ws.recv()
    except Exception:
        break
    data = json.loads(raw)
    if data.get("id") == tid:
        print("TITLE:", data.get("result", {}).get("result", {}).get("value"))
        break

ws.close()
