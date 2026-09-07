import hashlib, random, json

p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
n = G.order()


def solve_hnp(ta, Q, L, block=25):
    """ta = list of (t_i, a_i) with k_i = a_i + d*t_i mod n, 0 <= k_i < n/2^L.
    Recentred + BKZ. Returns d or None."""
    m = len(ta)
    B = n >> L
    half = B // 2
    M = Matrix(ZZ, m + 2, m + 2)
    for i, (t, a) in enumerate(ta):
        M[i, i] = n * n
        M[m, i] = n * t
        M[m + 1, i] = n * ((a - half) % n)      # recentre: |k - B/2| < B/2
    M[m, m] = B
    M[m + 1, m + 1] = n * B
    red = M.BKZ(block_size=block) if block else M.LLL()
    for row in red:
        if abs(row[m + 1]) == n * B and row[m] % B == 0:
            cand = Integer(row[m] // B) % n
            for g in (cand, n - cand):
                if g and g * G == Q:
                    return g
    return None


def selftest():
    for bias in [8, 6, 5, 4]:
        d = Integer(random.randrange(1, n)); Q = d * G
        ta = []
        for i in range(95):
            k = Integer(random.randrange(1, int(n >> bias)))
            r = Integer((k * G)[0]) % n
            h = Integer(int.from_bytes(hashlib.sha256(b"m%d" % i).digest(), "big")) % n
            s = inverse_mod(k, n) * (h + d * r) % n
            si = inverse_mod(s, n)
            ta.append((r * si % n, h * si % n))
        got = solve_hnp(ta, Q, bias)
        print("selftest bias %d -> %s" % (bias, "OK" if got == d else "FAIL"), flush=True)


if True:
    selftest()
