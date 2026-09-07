import sys, time, z3
sys.setrecursionlimit(100000)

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

I = [z3.BitVec(f'i{n}', 8) for n in range(18)]
sol = z3.Solver()
sol.set("timeout", 4000)  # ms per check() call
for x in I:
    sol.add(x >= 0x20, x <= 0x7e)

seen = 0
maxdepth = 0
stalls = 0
t0 = time.time()
BUDGET = 60 * 60  # 20 minutes overall

def timed_out():
    return time.time() - t0 > BUDGET

def rec(pc, st, fl, cur, depth):
    global seen, maxdepth, stalls
    while True:
        seen += 1
        maxdepth = max(maxdepth, depth)
        if seen % 20 == 0:
            print('steps', seen, 'depth', depth, 'pc', pc, 'stalls', stalls, 'elapsed', int(time.time()-t0), flush=True)
        if timed_out():
            print('BUDGET EXCEEDED, aborting', flush=True)
            raise SystemExit
        if depth > 3000 or pc < 0 or pc + 2 >= len(stream):
            return None
        raw_op = stream[pc]
        if raw_op > 17:
            return None
        case = REMAP[raw_op]
        if case > 16:
            return None
        u = pc & 0xffffffff
        eax0 = (u * 29) & 0xffffffff
        r8_0 = ((u >> 1) ^ 0xffffffc7) & 0xffffffff
        c = ((eax0 + r8_0 + 0x16) & 0xff) ^ stream[pc + 2]
        idx_full = ((eax0 + r8_0 - 0x4d) & 0xff) ^ stream[pc + 1]
        idx = idx_full & 0xf
        jdx = c & 0xf
        c8 = z3.BitVecVal(c, 8)

        if case == 16:
            r = sol.check()
            if r == z3.sat:
                m = sol.model()
                return bytes(m.eval(x).as_long() for x in I)
            return None
        if case == 0:
            pass
        elif case == 1:
            st[idx] = c8
        elif case == 2:
            st[idx] = st[idx] + c8
        elif case == 3:
            st[idx] = st[idx] ^ c8
        elif case == 4:
            st[idx] = st[idx] + st[jdx]
        elif case == 5:
            st[idx] = st[idx] ^ st[jdx]
        elif case == 6:
            if cur <= 17:
                st[idx] = I[cur]; cur += 1
            else:
                st[idx] = z3.BitVecVal(0, 8)
        elif case == 7:
            st[idx] = I[c] if c <= 17 else z3.BitVecVal(0, 8)
        elif case in (8, 9, 10, 11):
            if case == 8:
                cond = st[idx] == c8
            elif case == 9:
                cond = st[idx] == st[jdx]
            else:
                cond = fl
            branches = []
            for val in (True, False):
                asserted = cond if val else z3.Not(cond)
                sol.push()
                sol.add(asserted)
                r = sol.check()
                if r == z3.sat:
                    branches.append(val)
                elif r == z3.unknown:
                    stalls += 1
                    branches.append(val)  # optimistic: try it, but flagged as risky
                sol.pop()
            # try satisfiable-first branches in order, deepest recursion with push held
            for val in branches:
                sol.push()
                sol.add(cond if val else z3.Not(cond))
                if case in (8, 9):
                    npc = pc + 3
                    newfl = z3.BoolVal(val)
                else:
                    newfl = fl
                    if case == 10:
                        npc = pc + 3 + (c if c < 128 else c - 256) if val else pc + 3
                    else:
                        npc = pc + 3 + (c if c < 128 else c - 256) if not val else pc + 3
                r = rec(npc, list(st), newfl, cur, depth + 1)
                sol.pop()
                if r is not None:
                    return r
            return None
        elif case == 12:
            st[idx] = z3.RotateLeft(st[idx], c & 7)
        elif case == 13:
            st[idx] = z3.RotateRight(st[idx], c & 7)
        elif case == 14:
            tmp = (st[idx] + c8) ^ z3.BitVecVal(0xa7, 8)
            st[idx] = z3.RotateLeft(tmp, 3)
        elif case == 15:
            st[idx] = st[idx] * z3.BitVecVal(c | 1, 8)
        pc += 3; depth += 1

if __name__ == '__main__':
    try:
        ans = rec(0, [z3.BitVecVal(0, 8)] * 16, z3.BoolVal(False), 0, 0)
    except SystemExit:
        ans = None
        print('ABORTED after budget', flush=True)
    if ans:
        print('FOUND', ans)
    else:
        print('not found, explored', seen, 'stalls', stalls)
