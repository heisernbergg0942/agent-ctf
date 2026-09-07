import struct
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

I = [z3.BitVec(f'i{n}', 8) for n in range(18)]
base = z3.Solver()
# The checker intentionally requires each byte to be an index in [0, 17].
# Leave the bytes unconstrained here; the service wrapper renders the result.
for x in I:
    base.add(x >= 0, x <= 17)

def sx8(x):
    return z3.SignExt(24, x)

def run():
    # (pc, state expressions, flag expression, input cursor, solver, depth)
    todo = [(0, [z3.BitVecVal(0, 8)] * 16, z3.BoolVal(False), 0, base, 0)]
    seen = 0
    while todo:
        pc, st, fl, cur, sol, depth = todo.pop()
        while True:
            seen += 1
            if seen % 10000 == 0:
                print('states', len(todo), 'steps', seen, 'depth', depth)
            if depth > 12000 or pc < 0 or pc >= len(stream):
                break
            op = stream[pc]
            if op > 17:
                break
            if op == 16:
                if sol.check() == z3.sat:
                    m = sol.model(); ans = bytes(m.eval(x).as_long() for x in I)
                    print('FOUND', ans); return
                break
            # VM computes two indices and an 8-bit immediate.
            u = pc & 0xffffffff
            eax = (u * 29) & 0xffffffff
            r8 = ((u >> 1) ^ 0xffffffc7) & 0xffffffff
            c = ((eax + r8 + 0x16) & 0xff) ^ stream[pc + 2]
            idx = ((eax + r8 - 0x4d) & 0xff) & 15
            jdx = r8 & 15
            c8 = z3.BitVecVal(c, 8)
            if op == 0:
                pass
            elif op == 1:
                st[idx] = c8
            elif op == 2:
                st[idx] = st[idx] + c8
            elif op == 3:
                st[idx] = st[idx] ^ c8
            elif op == 4:
                st[idx] = st[idx] + st[jdx]
            elif op == 5:
                st[idx] = st[idx] ^ st[jdx]
            elif op == 6:
                if cur >= 18: break
                st[idx] = I[cur]; cur += 1
            elif op == 7:
                # Input index is immediate cl, or zero if out of range.
                st[idx] = I[c] if c <= 17 else z3.BitVecVal(0, 8)
            elif op == 8:
                cond = st[idx] == c8
                # comparisons overwrite the flag
                for val, branch in ((True, 1), (False, 0)):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(cond if val else z3.Not(cond))
                    if ss.check() == z3.sat:
                        if branch: todo.append((pc + 3, st.copy(), z3.BoolVal(True), cur, ss, depth + 1))
                        else: todo.append((pc + 3, st.copy(), z3.BoolVal(False), cur, ss, depth + 1))
                break
            elif op == 9:
                cond = st[idx] == st[jdx]
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(cond if val else z3.Not(cond))
                    if ss.check() == z3.sat:
                        todo.append((pc + 3, st.copy(), z3.BoolVal(val), cur, ss, depth + 1))
                break
            elif op == 10:
                # if flag set, add signed immediate to the PC; else fall through
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(fl if val else z3.Not(fl))
                    if ss.check() == z3.sat:
                        npc = pc + 3 + (c if c < 128 else c - 256) if val else pc + 3
                        todo.append((npc, st.copy(), fl, cur, ss, depth + 1))
                break
            elif op == 11:
                for val in (True, False):
                    ss = z3.Solver(); ss.add(sol.assertions()); ss.add(fl if val else z3.Not(fl))
                    if ss.check() == z3.sat:
                        npc = pc + 3 + (c if c < 128 else c - 256) if not val else pc + 3
                        todo.append((npc, st.copy(), fl, cur, ss, depth + 1))
                break
            elif op == 12:
                st[idx] = z3.RotateLeft(st[idx], c & 7)
            elif op == 13:
                st[idx] = z3.RotateRight(st[idx], c & 7)
            elif op == 14:
                st[idx] = st[idx] + c8
            elif op == 15:
                st[idx] = st[idx] * (c | 1)
            # op 17 is invalid jump-table data and op 16 accepted.
            pc += 3; depth += 1
            if pc > len(stream) - 3:
                break
    print('not found, explored', seen)

if __name__ == '__main__': run()
