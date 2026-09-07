import z3

SALT = 0x5c5c5c5c
SEED = 0x6c078965
C0 = 0xd9c7b1a3
targets = [0x17f2315f, 0x622ee16f, 0xb422e459, 0xdaefb10f, 0xd99b9ddb]

def rol32(x, r):
    return z3.RotateLeft(x, r)

def hash_words_z3(words10):
    H = z3.BitVecVal(SEED, 32)
    H = H ^ z3.BitVecVal(C0, 32); H = rol32(H, 5); H = H ^ z3.BitVecVal(SALT, 32)
    for _ in range(3):
        H = H ^ z3.BitVecVal(0, 32); H = rol32(H, 5); H = H ^ z3.BitVecVal(SALT, 32)
    for w in words10:
        H = H ^ w; H = rol32(H, 5); H = H ^ z3.BitVecVal(SALT, 32)
    return H

CHARSET = [ord(c) for c in "abcdefghijklmnopqrstuvwxyz0123456789.-"]

def solve_for(target, length, require_dot=True, timeout_ms=15000):
    s = z3.Solver()
    s.set("timeout", timeout_ms)
    bytesv = [z3.BitVec(f"b{i}", 8) for i in range(length)]
    for b in bytesv:
        s.add(z3.Or([b == c for c in CHARSET]))
    if require_dot:
        s.add(z3.Or([b == ord('.') for b in bytesv]))
    # first char not '.' or '-'
    s.add(bytesv[0] != ord('.'))
    s.add(bytesv[0] != ord('-'))
    s.add(bytesv[-1] != ord('.'))
    s.add(bytesv[-1] != ord('-'))
    buf = bytesv + [z3.BitVecVal(0, 8)] * (40 - length)
    words = []
    for i in range(10):
        b0, b1, b2, b3 = buf[i*4], buf[i*4+1], buf[i*4+2], buf[i*4+3]
        w = z3.ZeroExt(24, b0) | (z3.ZeroExt(24, b1) << 8) | (z3.ZeroExt(24, b2) << 16) | (z3.ZeroExt(24, b3) << 24)
        words.append(w)
    H = hash_words_z3(words)
    s.add(H == z3.BitVecVal(target, 32))
    r = s.check()
    if r == z3.sat:
        m = s.model()
        out = bytes([m[b].as_long() for b in bytesv])
        return out
    return None

if __name__ == "__main__":
    import sys
    results = {}
    for idx, t in enumerate(targets, start=1):
        found = None
        for L in list(range(4, 26)):
            res = solve_for(t, L, require_dot=True, timeout_ms=8000)
            if res:
                found = res
                print(f"target{idx} (len={L}): {res!r}")
                break
        if not found:
            print(f"target{idx}: dot-required search failed, trying without dot requirement")
            for L in range(1, 12):
                res = solve_for(t, L, require_dot=False, timeout_ms=8000)
                if res:
                    found = res
                    print(f"target{idx} (len={L}, no-dot): {res!r}")
                    break
        results[idx] = found
    print(results)
