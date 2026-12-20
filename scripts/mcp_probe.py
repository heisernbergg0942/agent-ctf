#!/usr/bin/env python3
"""Minimal raw stdio MCP probe: initialize + tools/list. Usage: mcp_probe.py <cmd...>"""
import json, subprocess, sys, threading, queue, time

cmd = sys.argv[1:]
if not cmd:
    print("usage: mcp_probe.py cmd ..."); sys.exit(2)

p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, bufsize=1)
q = queue.Queue()

def reader():
    for line in p.stdout:
        q.put(line)

def ereader():
    for line in p.stderr:
        sys.stderr.write("  [stderr] " + line)

threading.Thread(target=reader, daemon=True).start()
threading.Thread(target=ereader, daemon=True).start()

def send(obj):
    p.stdin.write(json.dumps(obj) + "\n"); p.stdin.flush()

def wait_id(target, timeout=45):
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
            msg = json.loads(line)
        except Exception:
            continue
        if msg.get("id") == target:
            return msg
    return None

send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                 "clientInfo": {"name": "probe", "version": "0"}}})
init = wait_id(1)
if not init:
    print("RESULT: FAIL (no initialize response)"); p.kill(); sys.exit(1)
info = init.get("result", {}).get("serverInfo", {})
print("RESULT: CONNECTED  server=%s %s proto=%s" % (
    info.get("name"), info.get("version"),
    init.get("result", {}).get("protocolVersion")))

send({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
send({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
tl = wait_id(2, timeout=60)
if tl and "result" in tl:
    tools = tl["result"].get("tools", [])
    print("TOOLS: %d" % len(tools))
    print("SAMPLE: " + ", ".join(t.get("name", "?") for t in tools[:15]))
else:
    print("TOOLS: FAIL " + json.dumps(tl)[:200])
p.kill()
