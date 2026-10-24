"""celestial order - forge an Ed25519 signature by colliding the nonce.

The challenge modified pyca/ed25519 in two ways that combine:
  * H(m) = md5(m||0) || md5(m||1) || md5(m||2) || md5(m||3)   (instead of sha512)
  * r = Hint(m + h[32:64])   instead of Hint(h[32:64] + m)     (argument order swapped)

Because the message comes FIRST, our message starts the MD5 input.  An MD5 collision pair at
offset 0 therefore collides for EVERY suffix -- the differential leaves the internal state
identical, so the secret 32-byte scalar prefix (and the per-i suffix) hash identically.  Two
different messages signed with the SAME nonce r give

    S1 - S2 = (H(R||A||m1) - H(R||A||m2)) * a   (mod l)

so the private scalar falls out by division, and any message can then be signed.

Usage: python3 solve.py --local        (spawns the shipped server with a dummy flag)
       python3 solve.py <host> <port>
"""
import hashlib
import os
import sys

from pwn import context, process, remote

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "local"))
import ed25519  # noqa: E402

context.log_level = "error"

TARGET = b"gimme the flag"
HERE = os.path.dirname(os.path.abspath(__file__))


def collision_pair():
    a = open(os.path.join(HERE, "extracted", "coll_fastcoll1.bin"), "rb").read()
    b = open(os.path.join(HERE, "extracted", "coll_fastcoll2.bin"), "rb").read()
    H = lambda m: b"".join(hashlib.md5(m + bytes([i])).digest() for i in range(4))  # noqa: E731
    assert a != b and len(a) == len(b)
    assert H(a) == H(b), "not a collision under the challenge hash"
    # the property that matters: it collides for ANY suffix (here: the secret prefix)
    assert H(a + bytes(range(32))) == H(b + bytes(range(32)))
    return a, b


def main():
    if "--local" in sys.argv:
        io = process(["python3", os.path.join(HERE, "local", "server.py")],
                     cwd=os.path.join(HERE, "local"))
    else:
        io = remote(sys.argv[1], int(sys.argv[2]))

    io.recvuntil(b"pk (hex): ")
    pk = bytes.fromhex(io.recvline().strip().decode())
    print(f"[*] pk = {pk.hex()}")

    m1, m2 = collision_pair()
    print(f"[*] colliding messages: {len(m1)} bytes each, differing in "
          f"{sum(1 for x, y in zip(m1, m2) if x != y)} bytes")

    def sign(msg):
        io.sendlineafter(b"command: ", b"sign")
        io.sendlineafter(b"message (hex): ", msg.hex().encode())
        return bytes.fromhex(io.recvline().strip().decode())

    s1, s2 = sign(m1), sign(m2)
    R1, S1 = s1[:32], ed25519.decodeint(s1[32:])
    R2, S2 = s2[:32], ed25519.decodeint(s2[32:])
    print(f"[*] R1 == R2 (the nonces collided): {R1 == R2}")
    assert R1 == R2, "nonce collision failed"

    c1 = ed25519.Hint(R1 + pk + m1)
    c2 = ed25519.Hint(R2 + pk + m2)
    assert c1 != c2, "challenges identical, need another pair"
    a = (S1 - S2) * pow(c1 - c2, -1, ed25519.l) % ed25519.l
    print(f"[*] private scalar recovered: a mod l = {a}")

    # sanity: check the recovered scalar by signing a fresh message locally and verifying it
    chk_msg = b"recovered-scalar self-test"
    r_chk = 12345
    R_chk = ed25519.scalarmult_B(r_chk)
    S_chk = (r_chk + ed25519.Hint(ed25519.encodepoint(R_chk) + pk + chk_msg) * a) % ed25519.l
    ed25519.checkvalid(ed25519.encodepoint(R_chk) + ed25519.encodeint(S_chk), chk_msg, pk)
    print("[*] scalar self-test: forged a signature on a fresh message, it verifies")

    # forge the target
    r = 1
    R = ed25519.scalarmult_B(r)
    h = ed25519.Hint(ed25519.encodepoint(R) + pk + TARGET)
    S = (r + h * a) % ed25519.l
    sig = ed25519.encodepoint(R) + ed25519.encodeint(S)
    ed25519.checkvalid(sig, TARGET, pk)          # must not raise
    print("[*] forged signature verifies locally; submitting")

    io.sendlineafter(b"command: ", b"verify")
    io.sendlineafter(b"signature (hex): ", sig.hex().encode())
    print("[+] server response:", io.recvline().strip().decode(errors="replace"))


if __name__ == "__main__":
    main()
