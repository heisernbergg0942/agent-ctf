import json, hashlib

d0 = json.load(open("sigs.json"))
council, sigs = d0["council"], d0["sigs"]
n = Integer(council["order"])
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
pub = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}

def hh(msg_hex):
    return Integer(int.from_bytes(hashlib.sha256(bytes.fromhex(msg_hex)).digest(), "big")) % n

def ta(sig):
    """k = a + d*t  (mod n)"""
    r, s_ = Integer(sig["r"]), Integer(sig["s"])
    si = inverse_mod(s_, n)
    return (r * si % n, hh(sig["msg"]) * si % n)

F = GF(n)
R = PolynomialRing(F, ["d", "A", "B"])
dv, Av, Bv = R.gens()

def check(dcand, sid):
    dcand = Integer(dcand) % n
    return dcand != 0 and dcand * G == pub[sid]

def attack(sid, neq=4, start=0):
    S = [x for x in sigs if x["signer_id"] == sid][start:start + neq + 1]
    if len(S) < neq + 1:
        return None
    K = []
    for sg in S:
        t, a = ta(sg)
        K.append(F(a) + dv * F(t))          # k_i as a polynomial in d
    eqs = [K[i + 1] - (Av * K[i] + Bv) for i in range(len(K) - 1)]
    I = R.ideal(eqs)
    try:
        V = I.variety()
    except Exception as e:
        return ("err", str(e)[:80])
    for sol in V:
        if check(sol[dv], sid):
            return Integer(sol[dv])
    return None

found = {}
for sid in range(7):
    res = attack(sid)
    if isinstance(res, Integer):
        print("SIGNER", sid, "LCG-broken PRIVKEY", res)
        found[sid] = res
    else:
        print("signer", sid, "->", res)

json.dump({str(k): str(v) for k, v in found.items()}, open("keys.json", "w"))
