import json, hashlib, sys

fn = sys.argv[1] if len(sys.argv) > 1 else "sigs2.json"
Ls = [Integer(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [1, 2, 3, 4]
MS = [Integer(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [330]
BLOCK = Integer(sys.argv[4]) if len(sys.argv) > 4 else Integer(0)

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
    return (r * si % n, h * si % n)

def solve(ta, Q, L, block=0):
    m = len(ta)
    B = n >> L
    half = B // 2
    M = Matrix(ZZ, m + 2, m + 2)
    for i, (t, a) in enumerate(ta):
        M[i, i] = n * n
        M[m, i] = n * t
        M[m + 1, i] = n * ((a - half) % n)
    M[m, m] = B
    M[m + 1, m + 1] = n * B
    red = M.BKZ(block_size=block) if block else M.LLL()
    for row in red:
        if abs(row[m + 1]) == n * B and row[m] % B == 0:
            c = Integer(row[m] // B) % n
            for g in (c, n - c):
                if g and g * G == Q:
                    return g
    return None

sids = sorted({s["signer_id"] for s in sigs})
for sid in sids:
    S = [x for x in sigs if x["signer_id"] == sid]
    for m in MS:
        if len(S) < m:
            continue
        ta = [prep(x) for x in S[:m]]
        for L in Ls:
            g = solve(ta, pub[sid], L, BLOCK)
            print("signer %d m=%d L=%d -> %s" % (sid, m, L, g if g else "no"), flush=True)
            if g:
                open("key_%d.txt" % sid, "w").write(str(g))
                break
