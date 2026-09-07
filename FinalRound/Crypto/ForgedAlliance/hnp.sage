import json, hashlib

d = json.load(open("sigs.json"))
council, sigs = d["council"], d["sigs"]
n = Integer(council["order"])
E = EllipticCurve(GF(Integer(0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff)),
                  [-3, Integer(0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b)])
G = E(Integer(0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296),
      Integer(0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5))

pub = {s["id"]: E(Integer(s["qx"]), Integer(s["qy"])) for s in council["signers"]}

def h(msg_hex):
    return Integer(int.from_bytes(hashlib.sha256(bytes.fromhex(msg_hex)).digest(), "big")) % n

def try_signer(sid, L, m=12):
    S = [x for x in sigs if x["signer_id"] == sid][:m]
    if len(S) < m:
        return None
    B = Integer(2) ** (256 - L)
    t, a = [], []
    for x in S:
        r, s_ = Integer(x["r"]), Integer(x["s"])
        si = inverse_mod(s_, n)
        t.append(r * si % n)
        a.append(h(x["msg"]) * si % n)
    M = Matrix(QQ, m + 2, m + 2)
    for i in range(m):
        M[i, i] = n
    for i in range(m):
        M[m, i] = t[i]
        M[m + 1, i] = a[i]
    M[m, m] = B / n
    M[m + 1, m + 1] = B
    for row in M.LLL():
        if row[m + 1] == B or row[m + 1] == -B:
            cand = Integer(row[m] * n / B) % n
            for guess in (cand, n - cand):
                if Integer(guess) * G == pub[sid]:
                    return Integer(guess)
    return None

found = {}
for sid in range(7):
    for L in [20, 24, 32, 48, 64, 96, 128, 160, 176, 192]:
        k = try_signer(sid, L)
        if k:
            print("SIGNER", sid, "leak", L, "PRIVKEY", k)
            found[sid] = k
            break
    else:
        print("signer", sid, "no bias found")

json.dump({str(k): str(v) for k, v in found.items()}, open("keys.json", "w"))
