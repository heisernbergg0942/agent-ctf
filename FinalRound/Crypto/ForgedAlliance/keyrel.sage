import json

d0 = json.load(open("sigs.json"))
council = d0["council"]
n = Integer(council["order"])
p = Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)
E = EllipticCurve(GF(p), [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))
Q = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}

print("== pairwise small scalar / offset relations ==")
SMALL = 4096
tbl = {}
P = E(0)
for c in range(SMALL):
    tbl[P] = c
    P = P + G

for i in range(7):
    for j in range(7):
        if i >= j:
            continue
        for lbl, D in (("Qi-Qj", Q[i] - Q[j]), ("Qi+Qj", Q[i] + Q[j])):
            if D in tbl:
                print(f"  {lbl} = {tbl[D]}*G   (signers {i},{j})")
        for c in range(2, 64):
            if Q[i] == c * Q[j]:
                print(f"  Q{i} = {c}*Q{j}")
            if Q[j] == c * Q[i]:
                print(f"  Q{j} = {c}*Q{i}")

print("== tiny private keys? (d < 2^22) ==")
for i in range(7):
    if Q[i] in tbl:
        print("  signer", i, "d =", tbl[Q[i]])
print("done")
