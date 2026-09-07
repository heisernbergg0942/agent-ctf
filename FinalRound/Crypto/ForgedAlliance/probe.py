#!/usr/bin/env python3
"""Test whether k is derived from the visible per-message 'nonce' field."""
import json, hashlib
from ecdsa.curves import NIST256p

d = json.load(open("sigs.json"))
sigs = d["sigs"]
n, G = NIST256p.order, NIST256p.generator

def cands(nonce_hex, msg_hex):
    raw = bytes.fromhex(nonce_hex)
    yield "int(nonce)", int(nonce_hex, 16)
    yield "sha256(nonce_bytes)", int.from_bytes(hashlib.sha256(raw).digest(), "big")
    yield "sha256(nonce_hexstr)", int.from_bytes(hashlib.sha256(nonce_hex.encode()).digest(), "big")
    yield "sha256(msg)", int.from_bytes(hashlib.sha256(bytes.fromhex(msg_hex)).digest(), "big")

hits = set()
for sg in sigs[:12]:
    m = json.loads(bytes.fromhex(sg["msg"]))
    r = int(sg["r"])
    for label, k in cands(m["nonce"], sg["msg"]):
        k %= n
        if k and (k * G).x() % n == r:
            hits.add(label)
print("k-derivation hits:", hits or "none")

# how large is the msg nonce field?
print("nonce hex len:", {len(json.loads(bytes.fromhex(s['msg']))['nonce']) for s in sigs})
