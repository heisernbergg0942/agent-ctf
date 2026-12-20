#!/usr/bin/env python3
"""Check for short effective nonce cycles using the service's free burst."""
import json
import socket
import ssl
from collections import defaultdict
from pathlib import Path

HOST = "crema-5e9a0284796c.35-240-188-210.sslip.io"
PORT = 1337
COUNT = 513
BATCH = 256


def main():
    raw = socket.create_connection((HOST, PORT), timeout=15)
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    sock = context.wrap_socket(raw, server_hostname=HOST)
    sock.settimeout(120)
    stream = sock.makefile("rwb", buffering=0)

    def recv():
        line = stream.readline()
        if not line:
            raise EOFError("connection closed")
        obj = json.loads(line)
        if not obj.get("ok", True):
            raise RuntimeError(obj)
        return obj

    def send(obj):
        stream.write(json.dumps(obj, separators=(",", ":")).encode() + b"\n")

    recv()  # greeting
    send({"cmd": "help"})
    chain_nonce = recv()["nonce"]
    receipts = []
    remaining = COUNT
    while remaining:
        size = min(remaining, BATCH)
        send({
            "cmd": "pour",
            "slips": ["00" * 16] * size,
            "nonce": chain_nonce,
        })
        reply = recv()
        receipts.extend(reply["receipts"])
        chain_nonce = reply["next_nonce"]
        remaining -= size
        print(f"received={len(receipts)} left={reply['left']} waited={reply['waited_s']}", flush=True)

    Path("cycle_probe_receipts.json").write_text(json.dumps(receipts, indent=2))
    by_nonce = defaultdict(list)
    by_ct = defaultdict(list)
    for i, receipt in enumerate(receipts):
        by_nonce[receipt["nonce"]].append(i)
        by_ct[(receipt["nonce"][:16], receipt["ct"], receipt["tag"])].append(i)
    print("nonce collisions:", [v for v in by_nonce.values() if len(v) > 1])
    print("prefix+ct+tag collisions:", [v for v in by_ct.values() if len(v) > 1])
    for distance in (1, 2, 16, 128, 256, 512):
        if distance < len(receipts):
            a, b = receipts[0], receipts[distance]
            print(
                f"distance={distance}: nonce={a['nonce']} -> {b['nonce']}; "
                f"same_ct={a['ct'] == b['ct']} same_tag={a['tag'] == b['tag']}"
            )
    sock.close()


if __name__ == "__main__":
    main()
