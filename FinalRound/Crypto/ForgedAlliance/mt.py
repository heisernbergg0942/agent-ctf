#!/usr/bin/env python3
"""Is the visible msg-nonce stream Mersenne Twister output?

CPython random.getrandbits(80) consumes 3 words: value = w0 | w1<<32 | (w2>>16)<<64.
Recover state from consecutive words, then predict the next nonce and compare.
"""
import json, sys

def untemper(y):
    y ^= y >> 18
    y ^= (y << 15) & 0xefc60000
    for _ in range(5):
        y ^= (y << 7) & 0x9d2c5680
    for _ in range(3):
        y ^= y >> 11
    return y & 0xffffffff


class MT:
    def __init__(self, state, idx=624):
        self.mt = list(state); self.idx = idx

    def gen(self):
        if self.idx >= 624:
            for i in range(624):
                y = (self.mt[i] & 0x80000000) + (self.mt[(i + 1) % 624] & 0x7fffffff)
                self.mt[i] = self.mt[(i + 397) % 624] ^ (y >> 1)
                if y % 2:
                    self.mt[i] ^= 0x9908b0df
            self.idx = 0
        y = self.mt[self.idx]; self.idx += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9d2c5680
        y ^= (y << 15) & 0xefc60000
        y ^= y >> 18
        return y & 0xffffffff

    def getrandbits80(self):
        w0, w1, w2 = self.gen(), self.gen(), self.gen()
        return w0 | (w1 << 32) | ((w2 >> 16) << 64)


d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "sigs.json"))
sigs = d["sigs"]
for s in sigs:
    m = json.loads(bytes.fromhex(s["msg"]))
    s["doc"], s["mnonce"] = m["doc"], m["nonce"]
sigs.sort(key=lambda x: x["doc"])
nonces = [int(s["mnonce"], 16) for s in sigs]
print("nonces:", len(nonces))

# hypothesis: nonces are consecutive getrandbits(80) with no other draws in between
words = []
for v in nonces:
    words.append(v & 0xffffffff)
    words.append((v >> 32) & 0xffffffff)
    words.append(((v >> 64) & 0xffff) << 16)   # only top 16 bits known
NEED = 624
# use only fully-known words: w0,w1 of each nonce -> pattern known/known/partial
# state recovery needs 624 *consecutive* outputs, so partial w2 blocks us;
# instead test the weaker claim: do w0/w1 pairs behave like MT at all?
state, ok = [], True
for i, w in enumerate(words[:NEED]):
    if i % 3 == 2:
        ok = False   # partial word - can't untemper reliably
        state.append(untemper(w))
    else:
        state.append(untemper(w))
print("note: every 3rd word is only 16-bit known ->", "approximate" if not ok else "exact")

mt = MT(state, idx=624)
pred = [mt.getrandbits80() for _ in range(3)]
obs = nonces[NEED // 3: NEED // 3 + 3]
print("predicted:", [hex(x) for x in pred])
print("observed :", [hex(x) for x in obs])
print("match:", pred[:1] == obs[:1])
