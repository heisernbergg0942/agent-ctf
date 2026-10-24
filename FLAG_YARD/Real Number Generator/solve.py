import math, struct, hashlib
from decimal import getcontext, Decimal as D
getcontext().prec = 28
xor = lambda A, B: bytes([a ^ b for a, b in zip(A, B)])

class RealNumberGenerator():
    def __init__(self, seed):
        self.state = seed
    def random(self):
        self.state = D(math.e) * D(self.state) % D(math.pi)
        return math.sqrt(math.fabs(math.sin(D(self.state)) + math.cos(D(self.state))))
    def next_bytes(self):
        while True:
            r = self.random()
            for b in struct.pack('d', r):
                yield b

seed = 22933217634325
enc = bytes.fromhex(open('extracted/output.txt').read().strip())
header = b'The flag is: '

# 1) independent re-sim: keystream from seed
g = RealNumberGenerator(seed).next_bytes()
ks = bytes(next(g) for _ in range(len(enc)))
print('ks13 from seed :', ks[:13].hex())
print('ks13 expected  :', bytes(a^b for a,b in zip(enc[:13], header)).hex())
print('match:', ks[:13] == bytes(a^b for a,b in zip(enc[:13], header)))

# 2) strip keystream from whole message, then un-shake the flag region
key = hashlib.shake_256(str(seed).encode()).digest(len(enc) - 13)
flag = bytes(a^b for a,b in zip(xor(enc[13:], ks[13:]), key))
print('flag bytes:', flag)
print('printable:', all(32 <= b < 127 for b in flag))