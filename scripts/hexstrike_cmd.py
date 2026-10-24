#!/usr/bin/env python3
"""Run a shell command through the local HexStrike server (POST /api/command).

Usage:  python3 scripts/hexstrike_cmd.py "<shell command>"
        echo "<shell command>" | python3 scripts/hexstrike_cmd.py
"""
import json
import sys
import urllib.request

SERVER = "http://127.0.0.1:8888/api/command"


def run(command, timeout=900, use_cache=False):
    payload = json.dumps({"command": command, "use_cache": use_cache}).encode()
    req = urllib.request.Request(SERVER, data=payload,
                                headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    try:
        res = run(cmd)
    except Exception as exc:
        print(f"[hexstrike unreachable: {type(exc).__name__}: {exc}]", file=sys.stderr)
        return 2
    out = res.get("stdout") or ""
    sys.stdout.write(out)
    if out and not out.endswith("\n"):
        sys.stdout.write("\n")
    if res.get("stderr"):
        sys.stderr.write("--- stderr ---\n" + res["stderr"])
    sys.stderr.write(f"[hexstrike rc={res.get('return_code')} "
                     f"{res.get('execution_time', 0):.2f}s timed_out={res.get('timed_out')}]\n")
    return 0 if res.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())
