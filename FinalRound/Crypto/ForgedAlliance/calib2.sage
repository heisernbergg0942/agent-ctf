import hashlib, random, sys, time

# how many signatures does each bias size actually need?
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
n = G.order()

BIASES = [Integer(x) for x in sys.argv[1].split(",")]
MS = [Integer(x) for x in sys.argv[2].split(",")]
BLOCK = Integer(sys.argv[3]) if len(sys.argv) > 3 else Integer(0)

def make(bias, m):
    d = Integer(random.randrange(1, n)); Q = d * G
    ta = []
    for i in range(m):
        k = Integer(random.randrange(1, int(n >> bias)))
        r = Integer((k * G)[0]) % n
        h = Integer(int.from_bytes(hashlib.sha256(b"m%d" % i).digest(), "big")) % n
        s = inverse_mod(k, n) * (h + d * r) % n
        si = inverse_mod(s, n)
        ta.append((r * si % n, h * si % n))
    return d, Q, ta

def solve(ta, Q, L, block):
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

for bias in BIASES:
    for m in MS:
        d, Q, ta = make(bias, m)
        t0 = time.time()
        g = solve(ta, Q, bias, BLOCK)
        print("bias=%2d m=%3d block=%s -> %s (%.0fs)" %
              (bias, m, BLOCK, "OK" if g == d else "fail", time.time() - t0), flush=True)
