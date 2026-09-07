#!/usr/bin/env python3
"""Cross-verify: does each signer's signature verify under each advertised key?"""
import json, hashlib, sys
from ecdsa.curves import NIST256p
from ecdsa.ellipticcurve import Point

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sigs.json"))
council, sigs = d["council"], d["sigs"]
n, G, curve = NIST256p.order, NIST256p.generator, NIST256p.curve
pub = {s["id"]: Point(curve, int(s["qx"]), int(s["qy"])) for s in council["signers"]}
ids = sorted(pub)

def H(m):
    return int.from_bytes(hashlib.sha256(bytes.fromhex(m)).digest(), "big") % n

def ver(sg, Q):
    r, s_ = int(sg["r"]), int(sg["s"])
    if not (0 < r < n and 0 < s_ < n):
        return False
    w = pow(s_, -1, n)
    P = (H(sg["msg"]) * w % n) * G + (r * w % n) * Q
    return P.x() % n == r

by = {}
for s in sigs:
    by.setdefault(s["signer_id"], []).append(s)

print("rows = signer that produced the sig, cols = key it was checked against")
print("     " + "".join(f"{j:>4}" for j in ids))
for i in ids:
    row = []
    for j in ids:
        okc = sum(ver(sg, pub[j]) for sg in by[i][:5])
        row.append(okc)
    print(f"  {i}: " + "".join(f"{v:>4}" for v in row))
