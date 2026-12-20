#!/usr/bin/env python3
import json
import socket
import ssl

HOST = "crema-5e9a0284796c.35-240-188-210.sslip.io"
PORT = 1337


def main():
    raw = socket.create_connection((HOST, PORT), timeout=10)
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    sock = context.wrap_socket(raw, server_hostname=HOST)
    stream = sock.makefile("rwb", buffering=0)

    def recv():
        line = stream.readline()
        if not line:
            raise EOFError("connection closed")
        obj = json.loads(line)
        print("RECV", json.dumps(obj, indent=2))
        return obj

    def send(obj):
        print("SEND", json.dumps(obj))
        stream.write(json.dumps(obj, separators=(",", ":")).encode() + b"\n")

    recv()
    send({"cmd": "help"})
    help_reply = recv()
    nonce = help_reply["nonce"]
    send({
        "cmd": "pour",
        "slips": [
            "00" * 16,
            "01" + "00" * 15,
            "02" + "00" * 15,
        ],
        "nonce": nonce,
    })
    pour_reply = recv()
    send({
        "cmd": "pour",
        "slips": ["03" + "00" * 15, "04" + "00" * 15, "05" + "00" * 15],
        "nonce": pour_reply["next_nonce"],
    })
    pour_reply2 = recv()
    send({"cmd": "status"})
    recv()
    sock.close()


if __name__ == "__main__":
    main()
