#!/usr/bin/env python3
from Crypto.Cipher import AES
from PIL import Image
import re
from math import prod
from sympy import integer_nthroot

txt = open("output.txt").read()

def get(name):
    return re.search(rf"^{name} = (.+)$", txt, re.M).group(1)

W = int(get("W"))
H = int(get("H"))
n = int(get("n"))
c = int(get("c"))
h = int(get("h"))
iv = bytes.fromhex(get("iv"))

chunks = []
for i in range(int(get("blocks"))):
    chunks.append(bytes.fromhex(get(f"d{i}")))

enc = b"".join(chunks)

# h is the RSA private exponent / decryption hint
key_int = pow(c, h, n)
key = key_int.to_bytes(16, "big")

print("[+] AES key:", key.hex())

pt = AES.new(key, AES.MODE_CTR, nonce=iv).decrypt(enc)

img_size = W * H * 3
img = Image.frombytes("RGB", (W, H), pt[:img_size])
img.save("recovered.png")
print("[+] Saved recovered.png")

tail = pt[img_size:]
print("[+] Tail:")
print(tail.decode(errors="ignore"))

pairs = re.findall(rb"(\d+) (\d+)", tail)

if len(pairs) >= 3:
    mods = [int(a) for a, b in pairs]
    cs = [int(b) for a, b in pairs]

    N = prod(mods)
    x = 0
    for ni, ci in zip(mods, cs):
        Mi = N // ni
        x += ci * Mi * pow(Mi, -1, ni)
    x %= N

    flag_int, exact = integer_nthroot(x, 3)
    flag = flag_int.to_bytes((flag_int.bit_length() + 7) // 8, "big")

    print("[+] cube exact:", exact)
    print("[+] flag bytes:", flag)

    m = re.search(rb"MPTC\{[^}]+\}", flag)
    if m:
        print("[+] FLAG:", m.group().decode())