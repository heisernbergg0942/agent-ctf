#!/usr/bin/env python3
import hashlib, time
from fpylll import IntegerMatrix, LLL, BKZ, GSO

ns = {}
exec(open('output.txt').read(), ns)
p, pairs = ns['p'], ns['pairs']

N, M, K = 30, 20, 1 << 260
A = [[pow(x, 29 - j, p) for j in range(N)] for x, _ in pairs]
y = [yy % p for _, yy in pairs]

def build():
    dim = M + N + 1
    L = IntegerMatrix(dim, dim)
    for i in range(M):
        L[i, i] = int(p)
    for j in range(N):
        for i in range(M):
            L[M + j, i] = A[i][j] % p
        L[M + j, M + j] = 1
    for i in range(M):
        L[dim - 1, i] = y[i]
    L[dim - 1, dim - 1] = K
    return L

def rowinfo(L, r):
    dim = L.nrows
    last = int(L[r, dim - 1])
    first = max(int(L[r, i]) for i in range(M))
    mid = [int(L[r, M + k]) for k in range(N)]
    midmax = max(abs(v) for v in mid)
    firstbits = first.bit_length() if first else 0
    midbits = midmax.bit_length() if midmax else 0
    ok = all(sum(A[i][j] * mid[j] for j in range(N)) % p == y[i] for i in range(M))
    return last, firstbits, midbits, ok

t0 = time.time()
L = build()
LLL.reduction(L)
print(f"LLL: {time.time()-t0:.1f}s")
print("rows sorted by mid-block max:")
infos = []
for r in range(L.nrows):
    last, firstbits, midbits, ok = rowinfo(L, r)
    infos.append((midbits, r, last, firstbits, ok))
for midbits, r, last, firstbits, ok in sorted(infos)[:10]:
    print(f"  row {r}: midbits={midbits} last={last} firstbits={firstbits} system_ok={ok}")

for beta in (25, 35, 45):
    t0 = time.time()
    L = build()
    BKZ.reduction(L, BKZ.Param(block_size=beta, max_time=180))
    print(f"BKZ-{beta}: {time.time()-t0:.1f}s")
    infos = []
    for r in range(L.nrows):
        last, firstbits, midbits, ok = rowinfo(L, r)
        infos.append((midbits, r, last, firstbits, ok))
    for midbits, r, last, firstbits, ok in sorted(infos)[:8]:
        print(f"  row {r}: midbits={midbits} last={last} firstbits={firstbits} system_ok={ok}")
    hit = any(ok for _, _, _, _, ok in infos)
    print(f"  -> any row satisfying system: {hit}")
    if hit:
        break
