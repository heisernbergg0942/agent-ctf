#!/usr/bin/env python3
"""Try deterministic 'no-driver' nonce derivations from public data."""
import json, hashlib, sys
from ecdsa.curves import NIST256p
from ecdsa.ellipticcurve import Point

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sigs.json"))
council, sigs = d["council"], d["sigs"]
n, G, curve = NIST256p.order, NIST256p.generator, NIST256p.curve
pub = {s["id"]: Point(curve, int(s["qx"]), int(s["qy"])) for s in council["signers"]}

def H(b):
    return int.from_bytes(hashlib.sha256(b).digest(), "big")

def cands(sg):
    raw = bytes.fromhex(sg["msg"])
    m = json.loads(raw)
    h = H(raw) % n
    doc = m["doc"]
    non = m["nonce"]
    sess = m["session"]
    yield "h", h
    yield "h+1", h + 1
    yield "doc", doc
    yield "doc+1", doc + 1
    yield "sha256(doc)", H(str(doc).encode())
    yield "sha256(session)", H(sess.encode())
    yield "int(nonce)", int(non, 16)
    yield "int(nonce)*2", int(non, 16) * 2
    yield "sha256(nonce)", H(bytes.fromhex(non))
    yield "sha256(nonce_str)", H(non.encode())
    yield "sha256(session+doc)", H((sess + str(doc)).encode())
    yield "sha256(msg)+doc", h + doc
    yield "h*doc", h * max(doc, 1)
    yield "int(msg)", int.from_bytes(raw, "big")
    yield "sha1(msg)", int.from_bytes(hashlib.sha1(raw).digest(), "big")
    yield "md5(msg)", int.from_bytes(hashlib.md5(raw).digest(), "big")
    yield "sha256(nonce+session)", H((non + sess).encode())

hits = {}
for sg in sigs[:40]:
    r, s_ = int(sg["r"]), int(sg["s"])
    h = H(bytes.fromhex(sg["msg"])) % n
    for label, k in cands(sg):
        k %= n
        if not k:
            continue
        # d = (s*k - h) / r
        dd = (s_ * k - h) * pow(r, -1, n) % n
        if dd and dd * G == pub[sg["signer_id"]]:
            hits.setdefault(label, []).append((sg["signer_id"], dd))
for label, v in hits.items():
    print("HIT", label, v[:3])
print("done;", "no hits" if not hits else f"{len(hits)} derivations work")
