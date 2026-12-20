#!/usr/bin/env python3
"""
Silt Beneath The Seal  (LMC Advanced CTF / Mekong Lance) - crypto

Chain:
  1. LWE n=1 with tiny secret+error:  b_i = a_i*(anchor+hidden_offset) + e_i (mod q)
     -> recover hidden_offset by CVP in a Kannan embedding lattice (fpylll).
  2. silt_lock: stones are SHA256-derived from the FULL secret P = anchor+offset.
     Need a 0/1 subset of 58 stones summing to `target` mod 2^54 that matches
     mask_sha256 -> solved with a 2^27/2^31 meet-in-the-middle (mitm.c).
  3. capsule: AES-256-GCM key = SHA256(min_be(P) || "|silt-vault-v2|" || mask)
     -> decrypt -> SUBMIT token.
"""
import os, sys, json, hashlib, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))


def recover_hidden_offset(data):
    from fpylll import IntegerMatrix, LLL, CVP
    q = int(data["modulus"])
    a = [int(s["a"]) for s in data["samples"]]
    b = [int(s["b"]) for s in data["samples"]]
    anchor = int(data["anchor"])
    eb = int(data["error_bound"])
    hbits = int(data["hidden_offset_bits"])
    k = len(a)
    d = [(b[i] - a[i] * anchor) % q for i in range(k)]

    # Kannan embedding: rows [q*e_i | 0], last row [a | 1]; target (d | 0)
    n = k + 1
    B = IntegerMatrix(n, n)
    for i in range(k):
        B[i, i] = q
    for j in range(k):
        B[k, j] = a[j]
    B[k, k] = 1
    LLL.reduction(B, delta=0.999)
    cv = CVP.closest_vector(B, [d[i] for i in range(k)] + [0])
    h = int(cv[k]) % q
    if h >= q // 2:
        h -= q

    # verify against every sample
    maxerr = 0
    for i in range(k):
        e = (d[i] - a[i] * h) % q
        if e >= q // 2:
            e -= q
        maxerr = max(maxerr, abs(e))
        if abs(e) >= eb:
            raise SystemExit("LWE recovery failed")
    if not (0 <= h < (1 << hbits)):
        raise SystemExit("recovered offset out of expected range")
    print(f"[*] hidden_offset = {h}  (max|e| = {maxerr} < {eb})")
    return h


def build_stones(P, sl):
    M = int(sl["modulus"]); count = int(sl["count"])
    salt = bytes.fromhex(sl["salt"])
    hb = P.to_bytes((P.bit_length() + 7) // 8, "big")
    return [int(hashlib.sha256(hb + b"|silt-lock-stone-v2|" + salt +
                               i.to_bytes(2, "big")).hexdigest(), 16) % M
            for i in range(count)]


def solve_subset_sum(P, sl, workdir):
    """Run the C meet-in-the-middle; return mask_bytes matching mask_sha256."""
    count = int(sl["count"]); T = int(sl["target"]); want = sl["mask_sha256"]
    stones = build_stones(P, sl)

    stones_txt = os.path.join(workdir, "stones.txt")
    out_txt = os.path.join(workdir, "mitm_out.txt")
    with open(stones_txt, "w") as f:
        f.write(str(T) + "\n")
        for s in stones:
            f.write(str(s) + "\n")

    binpath = os.path.join(workdir, "mitm")
    if not os.path.exists(binpath):
        subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp",
                        "-o", binpath, os.path.join(workdir, "mitm.c")], check=True)
    env = dict(os.environ, OMP_NUM_THREADS=os.environ.get("OMP_NUM_THREADS", "16"))
    subprocess.run([binpath, stones_txt, out_txt], check=True, env=env)

    Ms, As = [], []
    for line in open(out_txt):
        p = line.split()
        if p[0] == "M":
            Ms.append((int(p[1]), int(p[2])))
        elif p[0] == "A":
            As.append((int(p[1]), int(p[2])))

    nb = (count + 7) // 8
    for sa, bmask in Ms:
        for sa2, amask in As:
            if sa2 != sa:
                continue
            full = amask | (bmask << 27)
            mask = bytearray(nb)
            for j in range(count):
                if (full >> j) & 1:
                    mask[j // 8] |= 1 << (j % 8)
            mask = bytes(mask)
            if hashlib.sha256(mask).hexdigest() == want:
                print(f"[*] mask = {mask.hex()} (verified against mask_sha256)")
                return mask, full, stones
    raise SystemExit("no subset matched mask_sha256")


def decrypt_capsule(P, mask, data):
    from Crypto.Cipher import AES
    cap = data["capsule"]
    hb = P.to_bytes((P.bit_length() + 7) // 8, "big")
    key = hashlib.sha256(hb + b"|silt-vault-v2|" + mask).digest()
    c = AES.new(key, AES.MODE_GCM,
                nonce=bytes.fromhex(cap["nonce"]), mac_len=len(bytes.fromhex(cap["tag"])))
    c.update(cap["aad"].encode())
    return c.decrypt_and_verify(bytes.fromhex(cap["ct"]), bytes.fromhex(cap["tag"]))


def main():
    data = json.load(open(os.path.join(HERE, "instance.json")))
    h = recover_hidden_offset(data)
    anchor = int(data["anchor"])
    # NOTE: the stone/KDF "hidden_parameter" is the FULL secret anchor+offset,
    # not the bare offset.
    P = anchor + h
    print(f"[*] hidden_parameter (anchor+offset) = {P}")

    mask, full, stones = solve_subset_sum(P, data["silt_lock"], HERE)
    # sanity: subset actually sums to target
    M = int(data["silt_lock"]["modulus"])
    assert sum(stones[j] for j in range(len(stones)) if (full >> j) & 1) % M == int(data["silt_lock"]["target"]) % M

    pt = decrypt_capsule(P, mask, data)
    print("[+] capsule plaintext:", pt.decode(errors="replace"))
    token = json.loads(pt)["token"]
    print(f"[+] SUBMIT TOKEN: {token}")
    print(f"[+] FLAG: {token}")


if __name__ == "__main__":
    main()
