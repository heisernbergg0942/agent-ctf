#!/usr/bin/env python3
"""Drive the hijacked eino ReAct agent: queue a tool call, fire one chat turn,
print the tool result the agent hands back to us on its follow-up request."""
import json, os, sys, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
B = "http://13.250.10.247:8103"
TOKEN = open(os.path.join(HERE, "token.txt")).read().strip()
LOG = os.path.join(HERE, "agent_log.jsonl")
PLAN = os.path.join(HERE, "plan.json")


def curl(url, *args):
    return subprocess.run(["curl", "-s", "-m", "90", url, *args],
                          capture_output=True, text=True).stdout


def run_tool(name, args):
    json.dump([{"type": "tool", "name": name, "args": args},
               {"type": "say", "content": "ok"}], open(PLAN, "w"))
    before = sum(1 for _ in open(LOG)) if os.path.exists(LOG) else 0
    curl(f"{B}/api/v1/manager/assistant/chat",
         "-X", "POST", "-H", f"Authorization: Bearer {TOKEN}",
         "-H", "Content-Type: application/json",
         "-d", json.dumps({"messages": [{"role": "user", "content": "go"}]}))
    out = []
    for i, line in enumerate(open(LOG)):
        if i < before:
            continue
        for m in json.loads(line)["req"].get("messages", []):
            if m.get("role") == "tool":
                out.append(m.get("content", ""))
    return "\n".join(out)


if __name__ == "__main__":
    if sys.argv[1] == "sql":
        print(run_tool("run_sql", {"query": sys.argv[2]}))
    else:
        print(run_tool("rename_file", {"source": sys.argv[2], "destination": sys.argv[3]}))
