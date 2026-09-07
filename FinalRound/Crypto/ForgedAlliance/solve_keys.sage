import json, hashlib, sys

# solve_keys.sage <file> <m> <L-list> [block]   -> prints "KEY <sid> <d>"
fn = sys.argv[1]
M = Integer(sys.argv[2])
Ls = [Integer(x) for x in sys.argv[3].split(",")]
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

TA, Q = {}, {}
for sid in sorted({s["signer_id"] for s in sigs}):
    S = [x for x in sigs if x["signer_id"] == sid][:M]
    TA[sid] = [prep(x) for x in S]
    Q[sid] = pub[sid]

def solve(ta, Qp, L, block):
    m = len(ta)
    B = n >> L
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
                if g and g * G == Qp:
                    return g
    return None

found = {}
for L in Ls:
    for sid in sorted(TA):
        if sid in found:
            continue
        g = solve(TA[sid], Q[sid], L, BLOCK)
        if g:
            found[sid] = g
            print("KEY %d %d" % (sid, g), flush=True)
            if len(found) >= 2:
                sys.exit(0)
print("FOUND %d" % len(found), flush=True)
