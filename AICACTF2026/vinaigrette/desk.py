#!/usr/bin/env python3
"""Robust JSON-line client for the vinaigrette sealing desk (multi-line JSON)."""
import json, socket, ssl

HOST = "vinaigrette-0f99acb6650a.35-240-188-210.sslip.io"
PORT = 1337


class Desk:
    def __init__(self, host=HOST, port=PORT, timeout=60):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        self.sock = ctx.wrap_socket(socket.create_connection((host, port), timeout=timeout),
                                    server_hostname=host)
        self.sock.settimeout(timeout)
        self.buf = ""
        self.dec = json.JSONDecoder()
        self.banner = self.readline()

    def _fill(self):
        d = self.sock.recv(1 << 16)
        if not d:
            raise EOFError("closed")
        self.buf += d.decode("utf-8", "replace")

    def readline(self):
        # read one JSON value (may span multiple lines)
        while True:
            s = self.buf.lstrip()
            if s:
                try:
                    obj, end = self.dec.raw_decode(s)
                    self.buf = s[end:]
                    return obj
                except json.JSONDecodeError:
                    pass
            self._fill()

    def cmd(self, obj):
        self.sock.sendall((json.dumps(obj) + "\n").encode())
        return self.readline()

    def seal(self, msgs):
        return self.cmd({"cmd": "seal", "msgs": msgs})

    def order(self):
        return self.cmd({"cmd": "order"})

    def serve(self, ticket, seal):
        return self.cmd({"cmd": "serve", "ticket": ticket,
                         "seal": [int(x) % 13 for x in seal]})

    def check(self, digest, seal):
        return self.cmd({"cmd": "check", "digest": list(digest),
                         "seal": [int(x) % 13 for x in seal]})

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


if __name__ == "__main__":
    import sys
    d = Desk()
    print("BANNER keys:", list(d.banner.keys()))
    print(json.dumps(d.banner, indent=1)[:900])
    o = d.order()
    print("ORDER:", json.dumps(o))
    # seal one message
    r = d.seal(["probeA"])
    print("SEAL:", json.dumps(r)[:400])
    seal = r["seals"][0]
    dg = seal["digest"]
    sv = seal["seal"]
    print("check correct:", json.dumps(d.check(dg, sv))[:300])
    print("check wrong:", json.dumps(d.check([(x+1)%13 for x in dg], sv))[:300])
    print("serve wrong:", json.dumps(d.serve(o["ticket"], sv))[:300])
    print("status:", json.dumps(d.cmd({"cmd": "status"}))[:300])
    d.close()
