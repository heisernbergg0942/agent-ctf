#!/usr/bin/env python3
"""Reference solver for Double Exposure.

Two rolls encrypted under the same AES-CTR key+nonce means
    ciphertext_A XOR ciphertext_B == plaintext_A XOR plaintext_B
Since roll B's plaintext is provided (roll_b_backup.ppm), and
ciphertext_B = plaintext_B XOR keystream, we recover the keystream
directly, then apply it to roll A.

Usage: python3 solve.py [handout_dir]
"""
import os
import re
import sys

HANDOUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "dist", "handout"
)


def xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def main():
    with open(os.path.join(HANDOUT, "roll_a.enc"), "rb") as f:
        ct_a = f.read()
    with open(os.path.join(HANDOUT, "roll_b.enc"), "rb") as f:
        ct_b = f.read()
    with open(os.path.join(HANDOUT, "roll_b_backup.ppm"), "rb") as f:
        pt_b = f.read()

    assert len(ct_a) == len(ct_b) == len(pt_b), "length mismatch -- nonce reuse assumption broken"

    keystream = xor(ct_b, pt_b)
    pt_a = xor(ct_a, keystream)

    out_path = os.path.join(HANDOUT, "recovered_roll_a.ppm")
    with open(out_path, "wb") as f:
        f.write(pt_a)
    print("[+] wrote", out_path)

    m = re.search(rb"KTORM\{[^}]+\}", pt_a)
    if m:
        print("[SUCCESS] flag:", m.group(0).decode())
    else:
        raise SystemExit("[-] flag not found in recovered image bytes")


if __name__ == "__main__":
    main()
