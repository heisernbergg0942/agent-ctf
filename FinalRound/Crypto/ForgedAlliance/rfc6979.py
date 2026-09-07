#!/usr/bin/env python3
"""Deterministic (RFC6979-style) nonces derived from public data instead of the
private key would let us recompute k. Try plausible 'wrong secret' inputs."""
import json, hmac, hashlib, sys
from ecdsa.curves import NIST256p
from ecdsa.ellipticcurve import Point

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sigs.json"))
council, sigs = d["council"], d["sigs"]
n, G, curve = NIST256p.order, NIST256p.generator, NIST256p.curve
pub = {s["id"]: Point(curve, int(s["qx"]), int(s["qy"])) for s in council["signers"]}
name = {s["id"]: s["name"] for s in council["signers"]}
qx = {s["id"]: int(s["qx"]) for s in council["signers"]}

def i2o(x, l=32):
    return x.to_bytes(l, "big")

def rfc6979_k(x_oct, h_oct, hashf=hashlib.sha256):
    hl = hashf().digest_size
    V = b"\x01" * hl
    K = b"\x00" * hl
    K = hmac.new(K, V + b"\x00" + x_oct + h_oct, hashf).digest()
    V = hmac.new(K, V, hashf).digest()
    K = hmac.new(K, V + b"\x01" + x_oct + h_oct, hashf).digest()
    V = hmac.new(K, V, hashf).digest()
    while True:
        V = hmac.new(K, V, hashf).digest()
        k = int.from_bytes(V, "big")
        if 1 <= k < n:
            return k

def secrets_for(sid):
    yield "zero", i2o(0)
    yield "one", i2o(1)
    yield "qx", i2o(qx[sid] % (1 << 256))
    yield "sha256(name)", hashlib.sha256(name[sid].encode()).digest()
    yield "name-padded", name[sid].encode().ljust(32, b"\x00")[:32]
    yield "sid", i2o(sid)
    yield "session", hashlib.sha256(council["session"].encode()).digest()

hits = []
for sg in sigs[:20]:
    sid = sg["signer_id"]
    raw = bytes.fromhex(sg["msg"])
    h = int.from_bytes(hashlib.sha256(raw).digest(), "big") % n
    hoct = i2o(h)
    r, s_ = int(sg["r"]), int(sg["s"])
    for label, xo in secrets_for(sid):
        try:
            k = rfc6979_k(xo, hoct)
        except Exception:
            continue
        dd = (s_ * k - h) * pow(r, -1, n) % n
        if dd and dd * G == pub[sid]:
            print("HIT rfc6979 secret =", label, "signer", sid, "d =", dd)
            hits.append(label)
print("done;", "no hits" if not hits else set(hits))
