import json, hashlib, sys

fn = sys.argv[1] if len(sys.argv) > 1 else "sigs.json"
d0 = json.load(open(fn))
council, sigs = d0["council"], d0["sigs"]
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
n = G.order()
pub = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}

def prep(sig):
    r, s_ = Integer(sig["r"]), Integer(sig["s"])
    h = Integer(int.from_bytes(hashlib.sha256(bytes.fromhex(sig["msg"])).digest(), "big")) % n
    si = inverse_mod(s_, n)
    return (r * si % n, h * si % n)      # k = a + d*t  ->  (t, a)

by = {}
for s in sigs:
    by.setdefault(s["signer_id"], []).append(s)
sids = sorted(by)

F = GF(n)

def try_offset(A, B, shift=0, idx=(0, 1, 2)):
    """assume k_B,i = k_A,i + c  (c unknown constant); solve for dA,dB,c"""
    rows, rhs = [], []
    for i in idx:
        if i >= len(by[A]) or i + shift >= len(by[B]):
            return None
        tA, aA = prep(by[A][i])
        tB, aB = prep(by[B][i + shift])
        # aB + dB*tB - aA - dA*tA - c = 0
        rows.append([F(-tA), F(tB), F(-1)])
        rhs.append(F(aA - aB))
    M = Matrix(F, rows)
    if M.rank() < 3:
        return None
    sol = M.solve_right(vector(F, rhs))
    dA, dB = Integer(sol[0]), Integer(sol[1])
    if dA and dA * G == pub[A] and dB and dB * G == pub[B]:
        return (dA, dB, Integer(sol[2]))
    return None

print("== additive-offset relation between signer pairs ==", flush=True)
hit = None
for A in sids:
    for B in sids:
        if A == B:
            continue
        for shift in range(0, 3):
            r = try_offset(A, B, shift)
            if r:
                print("PAIR", A, B, "shift", shift, "dA", r[0], "dB", r[1], "c", r[2], flush=True)
                hit = (A, B, r)
if not hit:
    print("no additive relation found")
