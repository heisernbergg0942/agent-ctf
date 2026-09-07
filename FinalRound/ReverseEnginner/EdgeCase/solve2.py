import z3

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
base = z3.Solver()
for x in I:
    base.add(x >= 0x20, x <= 0x7e)   # printable flag chars

def run():
    todo = [(0, [z3.BitVecVal(0, 8)] * 16, z3.BoolVal(False), 0, base, 0)]
    seen = 0
    best_depth = 0
    while todo:
        pc, st, fl, cur, sol, depth = todo.pop()
        best_depth = max(best_depth, depth)
        while True:
            seen += 1
            if seen % 2000 == 0:
                print('states', len(todo), 'steps', seen, 'depth', depth, 'best', best_depth)
            if depth > 3000 or pc < 0 or pc + 2 >= len(stream):
                break
            raw_op = stream[pc]
            if raw_op > 17:
                break
            case = REMAP[raw_op]
            if case > 16:
                break
            u = pc & 0xffffffff
            eax0 = (u * 29) & 0xffffffff
            r8_0 = ((u >> 1) ^ 0xffffffc7) & 0xffffffff
            c = ((eax0 + r8_0 + 0x16) & 0xff) ^ stream[pc + 2]
            idx_full = ((eax0 + r8_0 - 0x4d) & 0xff) ^ stream[pc + 1]
            idx = idx_full & 0xf
            jdx = c & 0xf
            c8 = z3.BitVecVal(c, 8)

            if case == 16:
                if sol.check() == z3.sat:
                    m = sol.model()
                    ans = bytes(m.eval(x).as_long() for x in I)
                    print('FOUND', ans)
                    return ans
                break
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
            elif case == 8:
                cond = st[idx] == c8
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(cond if val else z3.Not(cond))
                    if ss.check() == z3.sat:
                        todo.append((pc + 3, list(st), z3.BoolVal(val), cur, ss, depth + 1))
                break
            elif case == 9:
                cond = st[idx] == st[jdx]
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(cond if val else z3.Not(cond))
                    if ss.check() == z3.sat:
                        todo.append((pc + 3, list(st), z3.BoolVal(val), cur, ss, depth + 1))
                break
            elif case == 10:
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(fl if val else z3.Not(fl))
                    if ss.check() == z3.sat:
                        npc = pc + 3 + (c if c < 128 else c - 256) if val else pc + 3
                        todo.append((npc, list(st), fl, cur, ss, depth + 1))
                break
            elif case == 11:
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(fl if val else z3.Not(fl))
                    if ss.check() == z3.sat:
                        npc = pc + 3 + (c if c < 128 else c - 256) if not val else pc + 3
                        todo.append((npc, list(st), fl, cur, ss, depth + 1))
                break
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
    print('not found, explored', seen)
    return None

if __name__ == '__main__':
    run()
