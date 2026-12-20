#!/usr/bin/env python3
"""Raw stdio MCP call: initialize, tools/list, then one tools/call.
Usage: mcp_call.py <tool> '<json args>' -- cmd ...
"""
import json, subprocess, sys, threading, queue, time

sep = sys.argv.index("--")
tool, args_json = sys.argv[1], json.loads(sys.argv[2])
cmd = sys.argv[sep + 1:]

p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.DEVNULL, text=True, bufsize=1)
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in p.stdout], daemon=True).start()

def send(o):
    p.stdin.write(json.dumps(o) + "\n"); p.stdin.flush()

def wait_id(t, timeout=180):
    end = time.time() + timeout
    while time.time() < end:
        try:
            line = q.get(timeout=max(0.1, end - time.time()))
        except queue.Empty:
            return None
        line = line.strip()
        if not line:
            continue
        try:
            m = json.loads(line)
        except Exception:
            continue
        if m.get("id") == t:
            return m
    return None

send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                 "clientInfo": {"name": "probe", "version": "0"}}})
if not wait_id(1, 120):
    print("INIT FAIL"); p.kill(); sys.exit(1)
send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
      "params": {"name": tool, "arguments": args_json}})
res = wait_id(3, 300)
print("CALL %s ->" % tool)
print(json.dumps(res, indent=1)[:2500] if res else "NO RESPONSE")
p.kill()
