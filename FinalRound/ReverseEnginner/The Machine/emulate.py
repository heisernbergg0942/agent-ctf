import struct

MASK = 0xffffffff

def u32(b, off): return struct.unpack('<I', b[off:off+4])[0]
def u16(b, off): return struct.unpack('<H', b[off:off+2])[0]
def rol32(x, n): 
    n &= 0x1f
    return ((x << n) | (x >> (32 - n))) & MASK if n else (x & MASK)
def ror32(x, n):
    n &= 0x1f
    return ((x >> n) | (x << (32 - n))) & MASK if n else (x & MASK)

# Engine 1: "Cog" VM
def engine1(block, input16):
    w = [u32(input16, i) for i in range(0, 16, 4)]
    opmap = block[0:16]
    consts = [u32(block, 0xd8 + 4*i) for i in range(16)]
    instrs = [u16(block, 0x10 + 2*i) for i in range(100)]
    for cx in instrs:
        opcode = (cx >> 12) & 0xf
        A = (cx >> 10) & 3
        B = (cx >> 8) & 3
        low = cx & 0xf
        cl = cx & 0xff
        op = opmap[opcode]
        if op == 1:    # MUL const
            w[A] = (w[A] * consts[low]) & MASK
        elif op == 2:  # XOR const
            w[A] ^= consts[low]
        elif op == 3:  # ADD const
            w[A] = (w[A] + consts[low]) & MASK
        elif op == 4:  # ROL
            w[A] = rol32(w[A], cl)
        elif op == 5:  # ROR
            w[A] = ror32(w[A], cl)
        elif op == 6:  # NOT
            w[A] = (~w[A]) & MASK
        elif op == 7:  # NEG
            w[A] = (-w[A]) & MASK
        elif op == 8:  # SWAP
            w[A], w[B] = w[B], w[A]
        elif op == 9:  # MOV
            w[A] = w[B]
        elif op == 10: # XOR reg
            w[A] ^= w[B]
        elif op == 11: # ADD reg
            w[A] = (w[A] + w[B]) & MASK
        elif op == 12: # SUB reg
            w[A] = (w[A] - w[B]) & MASK
        # else NOP
    return w[0] ^ w[1] ^ w[2] ^ w[3]

# Engine 2: "Weave" SPN
def engine2(block, input16):
    w = [u32(input16, i) for i in range(0, 16, 4)]
    key = [u32(block, 0x118 + 4*i) for i in range(4)]
    sbox = block[0x128:0x228]
    rcs = block[0x228:0x268]
    for rc in rcs:
        # shift-right with conditional xor (x * poly over GF(2))
        for i in range(4):
            if w[i] & 1:
                w[i] = ((w[i] >> 1) ^ key[i]) & MASK
            else:
                w[i] = (w[i] >> 1) & MASK
        rot = rc & 0x1f
        # sequential diffusion
        w[0] ^= rol32(w[1], rot)
        w[1] ^= rol32(w[2], rot)
        w[2] ^= rol32(w[3], rot)
        w[3] ^= rol32(w[0], rot)   # uses modified w[0]
        # S-box step
        for i in range(4):
            idx = (rc ^ w[i]) & 0xff
            w[i] = rol32((sbox[idx] ^ w[i]) & MASK, sbox[(idx+1) & 0xff])
    return w[0] ^ w[1] ^ w[2] ^ w[3]

# Engine 3: "Pulse" cellular automaton
def engine3(block, input16):
    w = [u32(input16, i) for i in range(0, 16, 4)]
    rules = block[0x268:0x2a8]
    rots = block[0x2a8:0x2e8]
    def sbit(i):
        i &= 0x7f
        return (w[i >> 5] >> (i & 31)) & 1
    for r8 in range(64):
        rule = rules[r8]
        rot = rots[r8]
        out = [0, 0, 0, 0]
        for i in range(128):
            b = sbit(i + 1) | (sbit(i) << 1) | (sbit(i + 127) << 2)
            if (rule >> b) & 1:
                out[i >> 5] |= 1 << (i & 31)
        g = (rule * 0x9e3779b9) & MASK
        for j in range(4):
            out[j] ^= rol32(g, 8 * j)
        for j in range(4):
            out[j] = rol32(out[j], rot & 0x1f)
        if (r8 & 0xf) == 0xf:
            out = [out[1], out[2], out[3], out[0]]
        w = out
    return w[0]

def decrypt(data):
    def u32b(off): return struct.unpack('<I', data[off:off+4])[0]
    key = []
    for i in range(16):
        w = u32b(0x4fc0 + (i % 13)*4)
        sh = (i*7) & 0x1f
        key.append((w >> sh) & 0xff)
    enc = data[0x40e0:0x40e0+0xed4]
    return bytes(b ^ key[i & 0xf] for i, b in enumerate(enc))

if __name__ == '__main__':
    data = open('the-machine','rb').read()
    plain = decrypt(data)
    secret = plain[0xec4:0xec4+16]
    print('secret:', secret, secret.hex())
    secret16 = secret  # 16 bytes
    for r in range(5):
        block = plain[r*0x2f4:(r+1)*0x2f4]
        t1 = u32(block, 0x2ec)
        t2 = u32(block, 0x2f0)
        f1 = engine1(block, secret16)
        f2 = engine2(block, secret16)
        f3 = engine3(block, secret16)
        ok1 = (f1 == (f2 ^ t1))
        ok2 = (f3 == (f2 ^ t1 ^ t2))
        print(f'round {r+1}: f1={f1:08x} f2={f2:08x} f3={f3:08x} t1={t1:08x} t2={t2:08x} check1={ok1} check2={ok2}')
