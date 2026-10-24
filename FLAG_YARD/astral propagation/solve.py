"""astral propagation - PCBC forgery using a padding oracle (no key needed).

The service only DECRYPTS and prints the flag when the plaintext equals
b'propagating cipher block chaining'.  So the task is to CONSTRUCT a ciphertext that
decrypts to that message.

PCBC as implemented (IV is transmitted as the first block):
    P1 = IV      ^ D(C1)
    P2 = P1      ^ C1 ^ D(C2)
    P3 = P2      ^ C2 ^ D(C3)
    ...  (each Pi feeds the next: that is the "propagation")

The only unknown is D(.), which a padding oracle on a TWO-block ciphertext
`IV' || X` hands over byte by byte, because then the whole plaintext is the single block
`P1 = IV' ^ D(X)` and `unpad(P1)` validates it.

Given D(.) at chosen points, the forgery is pure algebra.  With target blocks
A = MESSAGE[0:16], B = MESSAGE[16:32], G = the 15-byte PKCS#7 tail of the padded message:
    choose C3 freely        -> learn D(C3) -> C2 = D(C3) ^ G ^ B
    learn D(C2)             ->              C1 = D(C2) ^ A ^ B
    learn D(C1)             ->              IV = A ^ D(C1)
Then P1 = IV ^ D(C1) = A, P2 = A ^ C1 ^ D(C2) = B, P3 = B ^ C2 ^ D(C3) = G, i.e. exactly
the padded MESSAGE -> unpad -> MESSAGE -> the service prints the flag.

Usage:
    python3 solve.py --local                 # run the shipped server locally, dummy flag
    python3 solve.py <host> <port>           # attack the live instance
"""

import os
import sys

from pwn import context, process, remote

context.log_level = "error"

MESSAGE = b"propagating cipher block chaining"
BLK = 16

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def targets():
    """"The three plaintext blocks the forged ciphertext must decrypt to."""
    a = MESSAGE[:BLK]
    b = MESSAGE[BLK:2 * BLK]
    rest = MESSAGE[2 * BLK:]
    padlen = BLK - len(rest)
    g = rest + bytes([padlen]) * padlen
    assert len(a) == len(b) == len(g) == BLK
    return a, b, g


class Oracle:
    def __init__(self, io):
        self.io = io
        self.queries = 0

    def query(self, ct):
        self.queries += 1
        self.io.sendlineafter(b"ciphertext (hex): ", ct.hex().encode())
        line = self.io.recvline().decode(errors="replace").strip()
        if "failed" in line:
            return "bad"          # unpad raised
        if "incorrect" in line:
            return "pad-ok"       # valid padding, wrong message
        return "flag:" + line     # valid padding AND the exact message

    def recover_D(self, x):
        """Recover D(X) for a chosen block X, via the 2-block padding oracle."""
        assert len(x) == BLK
        d = bytearray(BLK)
        for pos in range(BLK - 1, -1, -1):
            padval = BLK - pos
            iv = bytearray(BLK)
            for j in range(pos + 1, BLK):
                iv[j] = d[j] ^ padval          # force P1[j] == padval
            found = None
            for guess in range(256):
                iv[pos] = guess
                if self.query(bytes(iv) + x) == "bad":
                    continue
                # Reject a candidate whose padding is LONGER than padval: flipping the
                # previous plaintext byte would break such a padding, whereas the true
                # candidate (padding exactly padval, spanning pos..15) survives the flip.
                if pos > 0:
                    iv2 = bytearray(iv)
                    iv2[pos - 1] ^= 0x01
                    if self.query(bytes(iv2) + x) == "bad":
                        continue
                found = guess
                break
            if found is None:
                raise RuntimeError(f"no candidate for byte {pos} of D({x.hex()})")
            d[pos] = found ^ padval
        return bytes(d)


def xor(*parts):
    out = bytearray(parts[0])
    for p in parts[1:]:
        out = bytearray(a ^ b for a, b in zip(out, p))
    return bytes(out)


def main():
    if "--local" in sys.argv:
        d = "/tmp/ap_local"
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "flag.txt"), "w") as f:
            f.write("FlagY{local_test_flag}\n")
        here = os.path.dirname(os.path.abspath(__file__))
        io = process(["python3", os.path.join(here, "server.py")], cwd=d)
    else:
        io = remote(sys.argv[1], int(sys.argv[2]))

    a, b, g = targets()
    print(f"[*] target blocks: A={a!r} B={b!r} G={g!r}")

    o = Oracle(io)
    c3 = bytes(BLK)                              # free choice
    d3 = o.recover_D(c3)
    print(f"[*] recovered D(C3) using {o.queries} queries")
    c2 = xor(d3, g, b)
    d2 = o.recover_D(c2)
    print(f"[*] recovered D(C2) using {o.queries} queries total")
    c1 = xor(d2, a, b)
    d1 = o.recover_D(c1)
    print(f"[*] recovered D(C1) using {o.queries} queries total")
    iv = xor(a, d1)

    ct = iv + c1 + c2 + c3
    print(f"[*] forged ciphertext ({len(ct)} bytes): {ct.hex()}")

    # independent check of the algebra, using only the recovered D values
    p1 = xor(iv, d1)
    p2 = xor(p1, c1, d2)
    p3 = xor(p2, c2, d3)
    print(f"[*] predicted plaintext blocks: {p1!r} {p2!r} {p3!r}")
    assert p1 + p2 + p3 == MESSAGE + bytes([BLK - len(MESSAGE[2 * BLK:])]) * (BLK - len(MESSAGE[2 * BLK:])), "algebra check failed"

    resp = o.query(ct)
    print(f"[*] total queries: {o.queries}")
    print(f"[+] server response: {resp}")


if __name__ == "__main__":
    main()
