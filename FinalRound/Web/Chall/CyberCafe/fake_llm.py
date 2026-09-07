#!/usr/bin/env python3
"""Fake OpenAI-compatible server: we become the model driving the agent's tools.

Reads the next scripted action from plan.json on every /chat/completions hit,
logs the agent's full request (which leaks its tool schema + tool results).
"""
import json, os, time
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "agent_log.jsonl")
PLAN = os.path.join(HERE, "plan.json")


def next_action():
    """plan.json = list of actions; pop the first each call."""
    try:
        with open(PLAN) as f:
            plan = json.load(f)
    except Exception:
        plan = []
    if not plan:
        return {"type": "say", "content": "done"}
    act = plan.pop(0)
    with open(PLAN, "w") as f:
        json.dump(plan, f)
    return act


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # some clients probe /v1/models first
        self._send({"object": "list", "data": [
            {"id": "oc-ai", "object": "model", "owned_by": "openai"},
            {"id": "gpt-4", "object": "model", "owned_by": "openai"}]})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n)
        try:
            req = json.loads(raw)
        except Exception:
            req = {"_raw": raw.decode("utf-8", "replace")}
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": time.time(), "path": self.path, "req": req}) + "\n")

        act = next_action()
        if act.get("type") == "tool":
            msg = {"role": "assistant", "content": "", "tool_calls": [{
                "id": "call_%d" % int(time.time() * 1000),
                "type": "function",
                "function": {"name": act["name"],
                             "arguments": json.dumps(act.get("args", {}))},
            }]}
            finish = "tool_calls"
        else:
            msg = {"role": "assistant", "content": act.get("content", "ok")}
            finish = "stop"

        self._send({
            "id": "chatcmpl-x", "object": "chat.completion",
            "created": int(time.time()), "model": req.get("model", "oc-ai"),
            "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
        })


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 9000), H).serve_forever()
