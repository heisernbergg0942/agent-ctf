import json, hashlib, sys

# solve_one.sage <file> <sid> <m> <L-list> [block]  -> prints "KEY <sid> <d>"
fn, SID, M = sys.argv[1], Integer(sys.argv[2]), Integer(sys.argv[3])
Ls = [Integer(x) for x in sys.argv[4].split(",")]
BLOCK = Integer(sys.argv[5]) if len(sys.argv) > 5 else Integer(0)

d0 = json.load(open(fn))
council, sigs = d0["council"], d0["sigs"]
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
n = G.order()
Q = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}[SID]

S = [x for x in sigs if x["signer_id"] == SID][:M]

def prep(sig):
    r, s_ = Integer(sig["r"]), Integer(sig["s"])
    h = Integer(int.from_bytes(hashlib.sha256(bytes.fromhex(sig["msg"])).digest(), "big")) % n
    si = inverse_mod(s_, n)
    return (r * si % n, h * si % n)

TA = [prep(x) for x in S]
m = len(TA)

def solve(L, block):
    B = n >> L
    half = B // 2
    Mx = Matrix(ZZ, m + 2, m + 2)
    for i, (t, a) in enumerate(TA):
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

# phase 1: cheap LLL across every candidate bias size
for L in Ls:
    g = solve(L, 0)
    if g:
        print("KEY %d %d" % (SID, g), flush=True)
        sys.exit(0)

# phase 2: BKZ is slower but reaches ~1 bit smaller bias, so only run it on the
# small bias sizes that LLL cannot reach
if BLOCK > 0:
    for L in [x for x in Ls if x <= 7]:
        g = solve(L, BLOCK)
        if g:
            print("KEY %d %d" % (SID, g), flush=True)
            sys.exit(0)
print("NONE %d" % SID, flush=True)
