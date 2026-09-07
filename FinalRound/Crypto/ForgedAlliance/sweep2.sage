import json, hashlib, sys

d0 = json.load(open("sigs.json"))
council, sigs = d0["council"], d0["sigs"]
n = Integer(council["order"])
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
pub = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}

def hh(m):
    return Integer(int.from_bytes(hashlib.sha256(bytes.fromhex(m)).digest(), "big")) % n

def prep(sig):
    r, s_ = Integer(sig["r"]), Integer(sig["s"])
    si = inverse_mod(s_, n)
    return (r * si % n, hh(sig["msg"]) * si % n)      # k = a + d*t

def run(sid, L, m):
    """integer-scaled HNP lattice; target row = (n*k_1..n*k_m, d*B, n*B)"""
    S = [x for x in sigs if x["signer_id"] == sid][:m]
    if len(S) < m:
        return None
    B = n >> L
    t, a = [], []
    for x in S:
        ti, ai = prep(x)
        t.append(ti); a.append(ai)
    M = Matrix(ZZ, m + 2, m + 2)
    for i in range(m):
        M[i, i] = n * n
        M[m, i] = n * t[i]
        M[m + 1, i] = n * a[i]
    M[m, m] = B
    M[m + 1, m + 1] = n * B
    for row in M.LLL():
        if abs(row[m + 1]) == n * B and row[m] % B == 0:
            cand = Integer(row[m] // B) % n
            for g in (cand, n - cand):
                if g and g * G == pub[sid]:
                    return g
    return None

sid = Integer(sys.argv[1]) if len(sys.argv) > 1 else None
targets = [sid] if sid is not None else range(7)
for s in targets:
    hit = None
    for L in [4, 5, 6, 3, 8]:
        g = run(s, L, 95)
        if g:
            hit = (L, g); break
    print("signer", s, "->", ("BROKEN L=%d d=%s" % hit) if hit else "no bias", flush=True)
