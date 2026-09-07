import json, hashlib, sys

# usage: attack2.sage <file> <mode: msb|lsb|diff> <L-list> <m> [block]
fn = sys.argv[1]
MODE = sys.argv[2]
Ls = [Integer(x) for x in sys.argv[3].split(",")]
M = Integer(sys.argv[4])
BLOCK = Integer(sys.argv[5]) if len(sys.argv) > 5 else Integer(0)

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
    return (r * si % n, h * si % n)         # k = a + d*t

def build(S, L, mode):
    """return list of (t,a) with 0 <= a + d*t < B under the hypothesis"""
    ta = [prep(x) for x in S]
    B = n >> L
    if mode == "msb":
        return ta, B
    if mode == "lsb":                        # k = 2^L * k'  ->  scale by inv(2^L)
        inv = inverse_mod(Integer(2) ** L, n)
        return [(t * inv % n, a * inv % n) for (t, a) in ta], B
    if mode == "diff":                       # k in [c, c+B) for unknown c
        out = []
        for i in range(1, len(ta)):
            out.append(((ta[i][0] - ta[0][0]) % n, (ta[i][1] - ta[0][1]) % n))
        return out, B
    raise ValueError(mode)

def solve(ta, Q, B, block=0):
    m = len(ta)
    half = B // 2
    Mx = Matrix(ZZ, m + 2, m + 2)
    for i, (t, a) in enumerate(ta):
        Mx[i, i] = n * n
        Mx[m, i] = n * t
        Mx[m + 1, i] = n * ((a - half) % n)
    Mx[m, m] = B
    Mx[m + 1, m + 1] = n * B
    red = Mx.BKZ(block_size=block) if block else Mx.LLL()
    for row in red:
        if abs(row[m + 1]) == n * B and row[m] % B == 0:
            c = Integer(row[m] // B) % n
            for g in (c, n - c):
                if g and g * G == Q:
                    return g
    return None

for sid in sorted({s["signer_id"] for s in sigs}):
    S = [x for x in sigs if x["signer_id"] == sid][:M]
    for L in Ls:
        ta, B = build(S, L, MODE)
        g = solve(ta, pub[sid], B, BLOCK)
        print("signer %d %s L=%d m=%d -> %s" % (sid, MODE, L, len(ta), g if g else "no"), flush=True)
        if g:
            open("key_%d.txt" % sid, "w").write(str(g))
            break
