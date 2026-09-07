from Crypto.Cipher import AES
from Crypto.Util.number import long_to_bytes
from PIL import Image
import re

txt = open("output.txt").read()

def get(x):
    return re.search(rf"^{x} = (.+)$", txt, re.M).group(1).strip()

W = int(get("W"))
H = int(get("H"))
n = Integer(get("n"))
e = Integer(get("e"))
h = Integer(get("h"))
c = Integer(get("c"))
iv = bytes.fromhex(get("iv"))
blocks = int(get("blocks"))

enc = b"".join(bytes.fromhex(get(f"d{i}")) for i in range(blocks))

# h is high half of p
B = 2^512
R.<x> = PolynomialRing(Zmod(n))
f = h * B + x

roots = f.small_roots(X=B, beta=0.5)
assert roots, "Coppersmith failed"

p = Integer(h * B + roots[0])
assert n % p == 0

q = n // p
phi = (p - 1) * (q - 1)
d = inverse_mod(e, phi)

key = long_to_bytes(int(power_mod(c, d, n))).rjust(16, b"\x00")
print("[+] AES key:", key.hex())

pt = AES.new(key, AES.MODE_CTR, nonce=iv).decrypt(enc)

img_len = W * H * 3
img = Image.frombytes("RGB", (W, H), pt[:img_len])
img.save("recovered.png")
print("[+] saved recovered.png")

tail = pt[img_len:]
print(tail.decode(errors="ignore"))

pairs = re.findall(rb"(\d+) (\d+)", tail)
ns = [Integer(a) for a, b in pairs]
cs = [Integer(b) for a, b in pairs]

N = prod(ns)
m3 = 0

for ni, ci in zip(ns, cs):
    Mi = N // ni
    m3 += ci * Mi * inverse_mod(Mi, ni)

m3 %= N
flag_int = Integer(m3).nth_root(3)
flag = long_to_bytes(int(flag_int))

print("[+] FLAG:", re.search(rb"MPTC\{[^}]+\}", flag).group().decode())
