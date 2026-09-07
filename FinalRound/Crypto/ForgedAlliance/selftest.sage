import hashlib, random

p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
n = G.order()

def make(bias_bits, m):
    d = Integer(random.randrange(1, n))
    Q = d * G
    out = []
    for i in range(m):
        k = Integer(random.randrange(1, int(n >> bias_bits)))
        R = k * G
        r = Integer(R[0]) % n
        h = Integer(int.from_bytes(hashlib.sha256(b"m%d" % i).digest(), "big")) % n
        s = inverse_mod(k, n) * (h + d * r) % n
        out.append((r, s, h))
    return d, Q, out

def solve(sigs, Q, L, m):
    B = n >> L
    t, a = [], []
    for (r, s, h) in sigs[:m]:
        si = inverse_mod(s, n)
        t.append(r * si % n); a.append(h * si % n)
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
                if g and g * G == Q:
                    return g
    return None

for bias in [8, 6, 4, 3]:
    d, Q, sg = make(bias, 95)
    got = solve(sg, Q, bias, 95)
    print("bias %d bits -> %s" % (bias, "RECOVERED" if got == d else "FAILED"), flush=True)
