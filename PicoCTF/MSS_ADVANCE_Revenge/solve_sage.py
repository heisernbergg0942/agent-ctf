#!/usr/bin/env sage -python
"""Kernel-lattice CVP via Sage exact closest_vector.
Run with: sage solve_sage.py  (or python3 if sage installed as module)
"""
import hashlib, time, sys
sys.path.insert(0, '.')

ns = {}
exec(open('output.txt').read(), ns)
p, pairs, enc_flag = ns['p'], ns['pairs'], ns['enc_flag']
N, M = 30, 20
A = [[pow(x, 29 - j, p) for j in range(N)] for x, _ in pairs]
y = [yy % p for _, yy in pairs]
print(f"p bits: {p.bit_length()}, pairs: {M}, vars: {N}", flush=True)

# ---- kernel lattice generators ----
rows = [list(A[i]) for i in range(M)]
for j in range(N):
    rows.append([p if k == j else 0 for k in range(N)])

from sage.all import ZZ, Matrix, vector
from sage.modules.free_module_integer import IntegerLattice

G = Matrix(ZZ, rows)                       # 50 x 30
L = IntegerLattice(G, lll_reduce=True)
print("kernel lattice reduced, det bits:", L.volume().abs().bit_length(), flush=True)

# ---- particular solution c0 ----
Amod = Matrix(GF(p), A)
bmod = vector(GF(p), y)
sol = Amod.solve_right(bmod)
c0 = [int(sol[j]) for j in range(N)]
print("particular solution found", flush=True)

target = vector(ZZ, [-c0[i] for i in range(N)])
t1 = time.time()
v = L.closest_vector(target)
print(f"closest_vector done in {time.time()-t1:.1f}s", flush=True)

c = [c0[i] + int(v[i]) for i in range(N)]
ok_range = all(0 <= cj < (1 << 256) for cj in c)
ok_sys = all(sum(A[i][j] * c[j] for j in range(N)) % p == y[i] for i in range(M))
print(f"in-range: {ok_range}, system: {ok_sys}", flush=True)

if not (ok_range and ok_sys):
    print("FAILED")
    raise SystemExit(1)

chain_ok = all(
    c[i + 1] == int.from_bytes(hashlib.sha256(c[i].to_bytes((c[i].bit_length() + 7) // 8 or 1, 'big')).digest(), 'big')
    for i in range(N - 1)
)
print("sha256 chain check:", chain_ok, flush=True)
if not chain_ok:
    print("FAILED: not the chain")
    raise SystemExit(1)

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
key = c[0].to_bytes(32, 'big')
ct = bytes.fromhex(enc_flag[1])
pt = unpad(AES.new(key, AES.MODE_CBC, b'\x00' * 16).decrypt(ct), 16)
print(f"FLAG: {pt.decode()}")
