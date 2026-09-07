import json, sys

d0 = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sigs.json"))
council = d0["council"]
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
n = G.order()
Q = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}

# (2,7) Shamir in the exponent: d_i = a0 + a1*x_i  ->  Q_i = A0 + x_i*A1
# test with x_i = i and x_i = i+1
print("== collinearity test ==")
for off in (0, 1):
    A1 = Q[1] - Q[0]          # corresponds to (x1-x0)*A1 = A1 when x=i
    ok = all(Q[i] == Q[0] + Integer(i) * A1 for i in range(7))
    print(f"  x_i = i+{off}: linear in exponent? {ok}")

# more general: is there ANY degree-1 fit, i.e. are the 7 points affinely dependent
# check second differences vanish
d2 = [Q[i + 2] - 2 * Q[i + 1] + Q[i] for i in range(5)]
print("  second differences all zero?", all(P.is_zero() for P in d2))
print("  second differences:", [("O" if P.is_zero() else "x") for P in d2])

# degree-2 (quorum 3) sanity check for comparison
d3 = [Q[i + 3] - 3 * Q[i + 2] + 3 * Q[i + 1] - Q[i] for i in range(4)]
print("  third differences all zero?", all(P.is_zero() for P in d3))
