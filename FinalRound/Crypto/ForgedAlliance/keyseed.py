#!/usr/bin/env python3
"""Are the per-session private keys generated from a guessable seed?"""
import json, random, hashlib, sys, time
from ecdsa.curves import NIST256p
from ecdsa.ellipticcurve import Point

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sigs.json"))
council = d["council"]
n, G, curve = NIST256p.order, NIST256p.generator, NIST256p.curve
Q = {s["id"]: Point(curve, int(s["qx"]), int(s["qy"])) for s in council["signers"]}
sess = council["session"]
print("session", sess)

def check(dv, sid=None):
    dv %= n
    if not dv:
        return None
    P = dv * G
    for i, q in Q.items():
        if P == q:
            return i
    return None

def seeds():
    yield sess, sess
    yield sess.replace("FA-", ""), sess.replace("FA-", "")
    for part in sess.split("-"):
        yield part, part
    yield "sha256(sess)", int.from_bytes(hashlib.sha256(sess.encode()).digest(), "big")
    yield "md5(sess)", int.from_bytes(hashlib.md5(sess.encode()).digest(), "big")
    yield "bytes", sess.encode()
    for c in (0, 1, 42, 1337, 2026):
        yield f"const{c}", c
    now = int(time.time())
    for i in range(0, 600):
        yield f"time-{i}", now - i

draws = [
    ("getrandbits256", lambda r: r.getrandbits(256) % n),
    ("randrange", lambda r: r.randrange(1, n)),
    ("randbelow-ish", lambda r: int.from_bytes(r.randbytes(32), "big") % n),
]

found = []
for label, sd in seeds():
    for dl, fn in draws:
        try:
            r = random.Random(sd)
        except Exception:
            continue
        try:
            vals = [fn(r) for _ in range(7)]
        except Exception:
            continue
        for idx, v in enumerate(vals):
            hit = check(v)
            if hit is not None:
                print(f"KEY HIT seed={label} draw={dl} pos={idx} -> signer {hit}")
                found.append((label, dl, idx, hit, v))
print("done;", "no seeded keygen found" if not found else f"{len(found)} hits")
