#!/usr/bin/env python3
"""MSS_ADVANCE Revenge — kernel-lattice CVP formulation.

y = A*c (mod p), 20 equations, 30 unknowns, 0 <= c_j < 2^256 (SHA-256 chain).
Any solution is c0 + v with c0 a particular solution mod p and v in the kernel
lattice L = {v : A*v = 0 mod p}  (dim 30, det = p^20, lambda_1 ~ 2^684).
The true c has norm ~2^258 << 2^684 -> v is the UNIQUE closest vector to -c0,
gap ~2^426. Babai nearest plane on an LLL/BKZ-reduced kernel basis nails it.
"""
import hashlib, time
from fpylll import IntegerMatrix, LLL, BKZ, CVP
from Crypto.Util.number import bytes_to_long, long_to_bytes
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

t0 = time.time()
ns = {}
exec(open('output.txt').read(), ns)
p, pairs, enc_flag = ns['p'], ns['pairs'], ns['enc_flag']
N, M = 30, 20
A = [[pow(x, 29 - j, p) for j in range(N)] for x, _ in pairs]
y = [yy % p for _, yy in pairs]
print(f"p bits: {p.bit_length()}, pairs: {M}, vars: {N}", flush=True)

# ---- kernel lattice generators: (A[i,:] mod p) rows + p*e_j rows, 50x30 ----
L = IntegerMatrix(M + N, N)
for i in range(M):
    for j in range(N):
        L[i, j] = A[i][j] % p
for j in range(N):
    L[M + j, j] = p

print("LLL on kernel lattice...", flush=True)
LLL.reduction(L)
basis = [[int(L[r, c]) for c in range(N)] for r in range(M + N) if any(int(L[r, c]) for c in range(N))]
assert len(basis) == N, f"rank {len(basis)} != {N}"
B = IntegerMatrix(N, N)
for r in range(N):
    for c in range(N):
        B[r, c] = basis[r][c]

# ---- particular solution c0 of A*c0 = y (mod p), free vars = 0 ----
def solve_modp(A, y, p):
    mat = [row[:] for row in A]
    b = list(y)
    pivots, r = [], 0
    for col in range(N):
        piv = next((i for i in range(r, M) if mat[i][col] % p), None)
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        b[r], b[piv] = b[piv], b[r]
        inv = pow(mat[r][col] % p, -1, p)
        mat[r] = [(v * inv) % p for v in mat[r]]
        b[r] = (b[r] * inv) % p
        for i in range(M):
            if i != r and mat[i][col] % p:
                f = mat[i][col] % p
                mat[i] = [(mat[i][c] - f * mat[r][c]) % p for c in range(N)]
                b[i] = (b[i] - f * b[r]) % p
        pivots.append(col)
        r += 1
        if r == M:
            break
    c0 = [0] * N
    for k, col in enumerate(pivots):
        c0[col] = b[k] % p
    return c0

c0 = solve_modp(A, y, p)
target = [-c0[i] for i in range(N)]

def run_babai(B, target, tag):
    print(f"Babai nearest plane ({tag})...", flush=True)
    v = CVP.babai(B, target)
    c = [c0[i] + v[i] for i in range(N)]
    ok = all(0 <= cj < 1 << 256 for cj in c)
    ok2 = all(sum(A[i][j] * c[j] for j in range(N)) % p == y[i] for i in range(M))
    print(f"  in-range: {ok}, system: {ok2}, c0 bits: {c[0].bit_length() if c[0] > 0 else 'neg'}", flush=True)
    return c, ok and ok2

c, good = run_babai(B, target, "LLL basis")
if not good:
    print("retrying with BKZ-25...", flush=True)
    B2 = IntegerMatrix(N, N)
    for r in range(N):
        for c in range(N):
            B2[r, c] = basis[r][c]
    BKZ.reduction(B2, BKZ.Param(block_size=25))
    c, good = run_babai(B2, target, "BKZ-25 basis")

if not good:
    print("FAILED: Babai did not find the bounded solution")
    raise SystemExit(1)

# ---- SHA-256 chain check: c_{i+1} = SHA256(c_i) ----
chain_ok = all(
    c[i + 1] == bytes_to_long(hashlib.sha256(long_to_bytes(c[i])).digest())
    for i in range(N - 1)
)
print("sha256 chain check:", chain_ok, flush=True)
if not chain_ok:
    print("FAILED: recovered coefficients are not the chain")
    raise SystemExit(1)

# ---- AES-CBC decrypt with MASTER_KEY = c_0 ----
key = long_to_bytes(c[0]).rjust(32, b'\x00')
ct = bytes.fromhex(enc_flag[1])
pt = unpad(AES.new(key, AES.MODE_CBC, b'\x00' * 16).decrypt(ct), 16)
print(f"FLAG: {pt.decode()}")
print(f"total time: {time.time() - t0:.1f}s")
