#!/usr/bin/env python3
import json, hashlib, collections
from ecdsa.curves import NIST256p

d = json.load(open("sigs.json"))
council, sigs = d["council"], d["sigs"]
n = NIST256p.order
G = NIST256p.generator

def H(msg_hex):
    return int.from_bytes(hashlib.sha256(bytes.fromhex(msg_hex)).digest(), "big") % n

# 1. confirm hash convention by verifying one signature per signer
from ecdsa.ellipticcurve import Point
curve = NIST256p.curve
pub = {}
for s in council["signers"]:
    pub[s["id"]] = Point(curve, int(s["qx"]), int(s["qy"]))

ok = collections.Counter()
for sg in sigs[:20]:
    r, s_, h = int(sg["r"]), int(sg["s"]), H(sg["msg"])
    w = pow(s_, -1, n)
    P = (h * w % n) * G + (r * w % n) * pub[sg["signer_id"]]
    ok[P.x() % n == r] += 1
print("verify sha256:", dict(ok))

# 2. per-signer stats on r, and doc/title structure
print("sigs per signer:", collections.Counter(s["signer_id"] for s in sigs))
m0 = json.loads(bytes.fromhex(sigs[0]["msg"]))
print("msg fields:", m0)
print("distinct docs:", len({json.loads(bytes.fromhex(s['msg']))['doc'] for s in sigs}))
print("distinct titles:", len({json.loads(bytes.fromhex(s['msg']))['title'] for s in sigs}))
print("distinct msg-nonces:", len({json.loads(bytes.fromhex(s['msg']))['nonce'] for s in sigs}))

# 3. size distribution of s and r (any obvious truncation?)
for sid in range(7):
    rs = [int(x["r"]) for x in sigs if x["signer_id"] == sid]
    ss = [int(x["s"]) for x in sigs if x["signer_id"] == sid]
    print(f"signer {sid}: min_r_bits={min(x.bit_length() for x in rs)} "
          f"min_s_bits={min(x.bit_length() for x in ss)} count={len(rs)}")
