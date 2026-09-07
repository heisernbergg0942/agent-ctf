#!/usr/bin/env python3
"""Symbolic MT19937 over GF(2): recover state from partially-observed outputs.

Each observed 80-bit nonce reveals 3 consecutive tempered words:
    value = w0 | w1<<32 | (w2>>16)<<64
so we learn all of w0, all of w1, and the top 16 bits of w2.

If signatures also draw their secret k from the same generator, the visible
nonces sit at a fixed stride C in the word stream. We test candidate strides;
a wrong stride shows up as an inconsistent linear system almost immediately.
"""
import json, random, sys

NW, WB = 624, 32
NBITS = NW * WB          # 19968 unknown state bits
MAGIC = 0x9908b0df


# ---------- symbolic machinery: a "form" is an int bitmask over NBITS unknowns ----------

def new_state_symbols():
    return [[1 << (i * WB + j) for j in range(WB)] for i in range(NW)]


def twist(mt):
    for i in range(NW):
        nxt = mt[(i + 1) % NW]
        y0 = nxt[0]                                   # low bit of y
        out = [0] * WB
        src = mt[(i + 397) % NW]
        for j in range(WB):
            # (y >> 1) bit j  ==  y bit j+1  ; y[31] = mt[i][31], y[j<31] = nxt[j]
            if j < 31:
                jb = j + 1
                ybit = mt[i][31] if jb == 31 else nxt[jb]
            else:
                ybit = 0
            v = src[j] ^ ybit
            if (MAGIC >> j) & 1:
                v ^= y0
            out[j] = v
        mt[i] = out


def temper(word):
    y = list(word)
    # y ^= y >> 11
    y = [y[j] ^ (y[j + 11] if j + 11 < WB else 0) for j in range(WB)]
    # y ^= (y << 7) & 0x9d2c5680
    y = [y[j] ^ ((y[j - 7] if j - 7 >= 0 else 0) if (0x9d2c5680 >> j) & 1 else 0)
         for j in range(WB)]
    # y ^= (y << 15) & 0xefc60000
    y = [y[j] ^ ((y[j - 15] if j - 15 >= 0 else 0) if (0xefc60000 >> j) & 1 else 0)
         for j in range(WB)]
    # y ^= y >> 18
    y = [y[j] ^ (y[j + 18] if j + 18 < WB else 0) for j in range(WB)]
    return y


class SymMT:
    """yields tempered output words as lists of 32 linear forms"""
    def __init__(self):
        self.mt = new_state_symbols()
        self.idx = NW

    def next_word(self):
        if self.idx >= NW:
            twist(self.mt)
            self.idx = 0
        w = temper(self.mt[self.idx])
        self.idx += 1
        return w


# ---------- online GF(2) elimination with consistency check ----------

class Solver:
    def __init__(self):
        self.piv = {}          # leading bit -> (form, rhs)

    def add(self, form, rhs):
        while form:
            p = form.bit_length() - 1
            if p in self.piv:
                f2, r2 = self.piv[p]
                form ^= f2
                rhs ^= r2
            else:
                self.piv[p] = (form, rhs)
                return True
        return rhs == 0        # False => contradiction => model wrong

    def solve(self):
        x = 0
        for p in sorted(self.piv):
            form, rhs = self.piv[p]
            v = rhs
            f = form & ~(1 << p)
            v ^= bin(f & x).count("1") & 1
            if v:
                x |= (1 << p)
        return x


def state_from_bits(x):
    return [(x >> (i * WB)) & 0xffffffff for i in range(NW)]


# ---------- reference MT for verification ----------

class MT:
    def __init__(self, state, idx=NW):
        self.mt = list(state); self.idx = idx

    def gen(self):
        if self.idx >= NW:
            for i in range(NW):
                y = (self.mt[i] & 0x80000000) | (self.mt[(i + 1) % NW] & 0x7fffffff)
                v = self.mt[(i + 397) % NW] ^ (y >> 1)
                if y & 1:
                    v ^= MAGIC
                self.mt[i] = v
            self.idx = 0
        y = self.mt[self.idx]; self.idx += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9d2c5680
        y ^= (y << 15) & 0xefc60000
        y ^= y >> 18
        return y & 0xffffffff

    def bits80(self):
        w0, w1, w2 = self.gen(), self.gen(), self.gen()
        return w0 | (w1 << 32) | ((w2 >> 16) << 64)

    def skip(self, k):
        for _ in range(k):
            self.gen()


def attack(nonces, stride, offset=0, need=None, verbose=True):
    """nonces: list of ints (80-bit) observed at word positions offset + i*stride"""
    sym = SymMT()
    forms = {}
    maxpos = offset + (len(nonces) - 1) * stride + 3
    want = set()
    for i in range(len(nonces)):
        base = offset + i * stride
        want.update((base, base + 1, base + 2))
    for pos in range(maxpos):
        w = sym.next_word()
        if pos in want:
            forms[pos] = w

    sol = Solver()
    used = 0
    for i, val in enumerate(nonces):
        base = offset + i * stride
        eqs = []
        for j in range(WB):
            eqs.append((forms[base][j], (val >> j) & 1))
        for j in range(WB):
            eqs.append((forms[base + 1][j], (val >> (32 + j)) & 1))
        for j in range(16):
            eqs.append((forms[base + 2][16 + j], (val >> (64 + j)) & 1))
        for f, b in eqs:
            if not sol.add(f, b):
                if verbose:
                    print(f"  stride={stride} off={offset}: INCONSISTENT at nonce {i}")
                return None
        used += 1
        if need and len(sol.piv) >= need and used >= need // 80:
            break
    return sol


def selftest():
    print("== selftest: simulated server ==")
    for stride in (3, 11):
        rnd = random.Random()
        seen = []
        for _ in range(300):
            seen.append(rnd.getrandbits(80))
            rnd.getrandbits(32 * (stride - 3)) if stride > 3 else None
        sol = attack(seen, stride, verbose=False)
        if sol is None:
            print(f"  stride {stride}: inconsistent (BUG)"); continue
        st = state_from_bits(sol.solve())
        mt = MT(st, idx=NW)
        ok = []
        for i in range(300):
            v = mt.bits80()
            if stride > 3:
                mt.skip(stride - 3)
            ok.append(v == seen[i])
        print(f"  stride {stride}: reproduced {sum(ok)}/300 observed nonces")


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
