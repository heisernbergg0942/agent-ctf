BIN = 'edge_case'
b = open(BIN, 'rb').read()
src = b[0x20a0:0x20a0 + 0x1bc9]
stream = []
s = 0xff0cecbd
for x in src:
    s = (s ^ ((s << 13) & 0xffffffff)) & 0xffffffff
    s = (s ^ (s >> 17)) & 0xffffffff
    s = (s ^ ((s << 5) & 0xffffffff)) & 0xffffffff
    stream.append(x ^ (s & 255))

REMAP = [6,5,8,7,4,12,0,13,15,14,1,2,11,9,17,10,16,3]

def rol8(x, n):
    n &= 7
    return ((x << n) | (x >> (8 - n))) & 0xff if n else x & 0xff

def ror8(x, n):
    n &= 7
    return ((x >> n) | (x << (8 - n))) & 0xff if n else x & 0xff

def run(inp, trace=None, max_steps=20000):
    regs = [0]*16
    pc = 0
    fl = False
    cur = 0
    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            return 'TIMEOUT', steps
        if pc < 0 or pc + 2 >= len(stream):
            return 'OOB', steps
        raw_op = stream[pc]
        if trace is not None:
            trace.append((pc, raw_op))
        if raw_op > 17:
            return 'REJECT', steps
        case = REMAP[raw_op]
        if case > 16:
            return 'REJECT', steps
        u = pc & 0xffffffff
        eax0 = (u * 29) & 0xffffffff
        r8_0 = ((u >> 1) ^ 0xffffffc7) & 0xffffffff
        c = ((eax0 + r8_0 + 0x16) & 0xff) ^ stream[pc+2]
        idx_full = ((eax0 + r8_0 - 0x4d) & 0xff) ^ stream[pc+1]
        idx = idx_full & 0xf
        jdx = c & 0xf
        npc = pc + 3
        if case == 0:
            pass
        elif case == 1:
            regs[idx] = c
        elif case == 2:
            regs[idx] = (regs[idx] + c) & 0xff
        elif case == 3:
            regs[idx] = (regs[idx] ^ c) & 0xff
        elif case == 4:
            regs[idx] = (regs[idx] + regs[jdx]) & 0xff
        elif case == 5:
            regs[idx] = (regs[idx] ^ regs[jdx]) & 0xff
        elif case == 6:
            if cur <= 17:
                regs[idx] = inp[cur]; cur += 1
            else:
                regs[idx] = 0
        elif case == 7:
            regs[idx] = inp[c] if c <= 17 else 0
        elif case == 8:
            fl = (regs[idx] == c)
        elif case == 9:
            fl = (regs[idx] == regs[jdx])
        elif case == 10:
            if fl:
                npc = pc + 3 + (c if c < 128 else c - 256)
        elif case == 11:
            if not fl:
                npc = pc + 3 + (c if c < 128 else c - 256)
        elif case == 12:
            regs[idx] = rol8(regs[idx], c)
        elif case == 13:
            regs[idx] = ror8(regs[idx], c)
        elif case == 14:
            cl = (c + regs[idx]) & 0xff
            cl ^= 0xa7
            cl = rol8(cl, 3)
            regs[idx] = cl
        elif case == 15:
            regs[idx] = (regs[idx] * (c | 1)) & 0xff
        elif case == 16:
            return 'ACCEPT', steps
        pc = npc

if __name__ == '__main__':
    trace = []
    result, steps = run([ord('A')]*18, trace=trace)
    print(result, steps)
    # compare to real trace
    real = []
    with open('/tmp/real_trace.txt') as f:
        for line in f:
            pc_s, op_s = line.strip().split(',')
            real.append((int(pc_s), int(op_s)))
    ok = True
    for i, (r, t) in enumerate(zip(real, trace)):
        if r != t:
            print("MISMATCH at step", i, "real", r, "sim", t)
            ok = False
            break
    print("lengths:", len(real), len(trace))
    if ok:
        print("ALL MATCH for compared length")
