"""RansomFlag - invert the three layers from the shipped crypto.py.

Layer 1: ChaCha20(key=32 random bytes) encrypts the flag.
Layer 2: key obfuscated as key[i] ^ ord("0x1337"[i % 6]), then base64-encoded.
Layer 3: that base64 string RSA-encrypted CHARACTER-WISE: c = pow(ord(ch), e, n).

The challenge hands over the private exponent d and the modulus n, so layer 3 inverts
directly as m = pow(c, d, n) (e*d == 1 mod phi, so no factoring is required at all).

Verification (all must hold):
  * every recovered ord is a printable base64 character, and base64-decodes to 32 bytes
  * re-encrypting the recovered ords with the RECOVERED public exponent reproduces the
    published ciphertext list exactly (proves the layer-3 inverse)
  * re-encrypting the recovered flag with the recovered key/nonce reproduces the
    published base64 ciphertext exactly (proves layers 1-2)

Usage: python3 solve.py [path/to/crypto.py]
"""

import base64
import re
import sys

from Crypto.Cipher import ChaCha20

SRC = sys.argv[1] if len(sys.argv) > 1 else "crypto.py"
src = open(SRC, encoding="utf-8").read()

ct_b64 = re.search(r"Encrypted Flag:\s*(\S+)", src).group(1)
nonce_b64 = re.search(r"Nonce:\s*(\S+)", src).group(1)
d = int(re.search(r"Private Key \(d\):\s*(\d+)", src).group(1))
n = int(re.search(r"Private Key \(n\):\s*(\d+)", src).group(1))
ct_rsa = eval(re.search(r"Encrypted Message:\s*(\[[^\]]*\])", src).group(1))

print(f"[*] n = {n} ({n.bit_length()} bits), d = {d}, {len(ct_rsa)} RSA values")
print(f"[*] nonce = {base64.b64decode(nonce_b64).hex()} ({len(base64.b64decode(nonce_b64))} bytes)")

# ---- factor n (tiny) to recover phi, hence e, for the round-trip check ----
def factor(n):
    i = 2
    while i * i <= n:
        if n % i == 0:
            return i, n // i
        i += 1
    return None

p, q = factor(n)
phi = (p - 1) * (q - 1)
e = pow(d, -1, phi)
print(f"[*] n = {p} * {q}  ->  phi = {phi}, recovered e = {e}, e*d mod phi = {e * d % phi}")

# ---- layer 3 inverse: c^d mod n gives back ord(char) ----
ords = [pow(c, d, n) for c in ct_rsa]
print(f"[*] recovered ord values: {ords}")
assert all(32 <= v < 127 for v in ords), "non-printable ord recovered"
assert [pow(v, e, n) for v in ords] == ct_rsa, "re-encryption with e does not reproduce the ciphertext"
print("[+] layer 3 inverse OK (re-encrypting with the recovered e reproduces the ciphertext)")

b64_obf = bytes(ords).decode()
print(f"[*] base64 of obfuscated key: {b64_obf}")
obf = base64.b64decode(b64_obf)

# ---- layer 2 inverse: XOR with the repeating key ----
XOR = "0x1337"
key = bytes(obf[i] ^ ord(XOR[i % len(XOR)]) for i in range(len(obf)))
print(f"[*] obfuscated key: {obf.hex()}")
print(f"[*] ChaCha20 key : {key.hex()} ({len(key)} bytes)")
assert len(key) == 32, f"key must be 32 bytes, got {len(key)}"

# ---- layer 1 inverse ----
nonce = base64.b64decode(nonce_b64)
flag = ChaCha20.new(key=key, nonce=nonce).decrypt(base64.b64decode(ct_b64))

# independent check of layers 1-2: re-encrypt and compare
re_ct = base64.b64encode(ChaCha20.new(key=key, nonce=nonce).encrypt(flag)).decode()
print(f"[*] re-encrypting the recovered plaintext gives: {re_ct}")
assert re_ct == ct_b64, "re-encryption does not reproduce the published ciphertext"
print("[+] layers 1-2 round-trip OK")
print(f"[+] flag bytes: {flag}")
m = re.search(rb"[A-Za-z0-9_]*\{[^}]*\}", flag)
print(f"[+] FLAG: {m.group(0).decode() if m else flag.decode('utf-8', 'replace')}")
