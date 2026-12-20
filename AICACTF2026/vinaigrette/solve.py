#!/usr/bin/env python3
"""Vinaigrette (AICA CTF 2026) solver scaffolding.

Protocol: JSON lines over TLS.  The dressing is 24 homogeneous quadratic forms
D_j(s) = s^T M_j s over GF(13) in n=56 variables -- a UOV public key with
m=24 equations, o=24 oil variables and v=32 vinegar variables.

Phase 1 (implemented below): recover the public matrices from the seal oracle.
Phase 2 (key recovery) and Phase 3 (forge + serve) are plugged in once an oil
subspace basis is available.
"""
import argparse, hashlib, json, socket, ssl, sys, time
import numpy as np

HOST = "vinaigrette-0f99acb6650a.35-240-188-210.sslip.io"
PORT = 1337
P = 13
N = 56
M = 24
MON = [(i, j) for i in range(N) for j in range(i, N)]  # 1596 quadratics


class Desk:
    def __init__(self, host=HOST, port=PORT):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        self.sock = ctx.wrap_socket(socket.create_connection((host, port), timeout=15),
                                    server_hostname=host)
        self.sock.settimeout(120)
        self.buf = b""
        self.banner = self.readline()

    def readline(self):
        while b"\n" not in self.buf:
            d = self.sock.recv(1 << 20)
            if not d:
                raise EOFError("desk closed")
            self.buf += d
        line, self.buf = self.buf.split(b"\n", 1)
        return json.loads(line)

    def cmd(self, obj):
        self.sock.sendall((json.dumps(obj) + "\n").encode())
        return self.readline()

    def seal(self, msgs):
        return self.cmd({"cmd": "seal", "msgs": msgs})["seals"]

    def order(self):
        return self.cmd({"cmd": "order"})

    def serve(self, ticket, seal):
        return self.cmd({"cmd": "serve", "ticket": ticket, "seal": [int(x) % P for x in seal]})

    def close(self):
        self.sock.close()


def digest(msg):
    x = hashlib.shake_256(("vinaigrette|" + msg).encode()).digest(1024)
    return [b % P for b in x if b < 247][:M]


def collect(desk, count):
    """Collect `count` verified (digest, seal) pairs from the oracle."""
    out = []
    for base in range(0, count, 128):
        msgs = [f"m{base+i}" for i in range(min(128, count - base))]
        for msg, item in zip(msgs, desk.seal(msgs)):
            assert digest(msg) == item["digest"], "digest derivation mismatch"
            out.append((np.array(item["digest"], dtype=np.int64),
                        np.array(item["seal"], dtype=np.int64)))
    return out


def design(seals):
    X = np.stack(seals, axis=0) % P
    cols = [X[:, i] * X[:, j] for i, j in MON]
    cols += [X[:, i] for i in range(N)]
    cols.append(np.ones(len(X), dtype=np.int64))
    return np.stack(cols, axis=1) % P


def solve_mod(A, B, p=P):
    """Solve A X = B over GF(p); return None if inconsistent."""
    A = A.copy() % p
    B = B.copy() % p
    M_ = np.concatenate([A, B], axis=1).astype(np.int64)
    piv, r = [], 0
    for c in range(A.shape[1]):
        nz = np.nonzero(M_[r:, c])[0]
        if not len(nz):
            continue
        i = r + nz[0]
        if i != r:
            M_[[r, i]] = M_[[i, r]]
        iv = pow(int(M_[r, c]), -1, p)
        M_[r] = (M_[r] * iv) % p
        idx = np.nonzero(M_[r + 1:, c])[0] + r + 1
        if len(idx):
            M_[idx] = (M_[idx] - np.outer(M_[idx, c], M_[r])) % p
        piv.append(c)
        r += 1
        if r == M_.shape[0]:
            break
    if r < A.shape[1]:
        if any(np.any(M_[rr, A.shape[1]:] != 0) for rr in range(r, M_.shape[0])):
            return None
    X = np.zeros((A.shape[1], B.shape[1]), dtype=np.int64)
    for i, c in enumerate(reversed(piv)):
        row = r - 1 - i
        X[c] = (M_[row, A.shape[1]:] - M_[row, :A.shape[1]] @ X) % p
    return X


def fit_public(pairs, train=None):
    """Recover the 24 symmetric matrices M_j with d_j = s^T M_j s."""
    seals = np.array([s for _, s in pairs], dtype=np.int64)
    digests = np.array([d for d, _ in pairs], dtype=np.int64)
    A = design(seals)
    k = train or min(len(pairs), 1700)
    X = solve_mod(A[:k], digests[:k])
    assert X is not None and np.array_equal((A @ X) % P, digests), "public key fit failed"
    mats = np.zeros((M, N, N), dtype=np.int64)
    for j in range(M):
        t = 0
        for i, (a, b) in enumerate(MON):
            c = int(X[t, j]) % P
            mats[j, a, b] = (mats[j, a, b] + c) % P
            if a != b:
                mats[j, b, a] = (mats[j, b, a] + c) % P
            t += 1
    return mats


def evaluate(mats, s):
    s = np.asarray(s, dtype=np.int64) % P
    return np.array([int(s @ mats[j] @ s % P) for j in range(M)], dtype=np.int64)


def forge(mats, oil_basis, target, tries=200):
    """Given a basis U of a 24-dim totally isotropic subspace, forge a seal.

    P(v + U c) = P(v) + 2 * (v^T M_j U)_j * c  (mod 13), because U^T M_j U = 0.
    Pick random v until that 24x24 matrix is invertible, then solve for c.
    """
    U = np.asarray(oil_basis, dtype=np.int64) % P
    target = np.asarray(target, dtype=np.int64) % P
    assert all(np.all((U.T @ mats[j] @ U) % P == 0) for j in range(M)), \
        "basis is not totally isotropic"
    rng = np.random.default_rng()
    for _ in range(tries):
        v = rng.integers(0, P, size=N, dtype=np.int64)
        L = np.array([[int(v @ mats[j] @ U[:, k] % P) for k in range(U.shape[1])]
                      for j in range(M)], dtype=np.int64) % P
        if np.any(L == 0):
            # check rank cheaply; invertible needed
            pass
        # solve L c = target - P(v)
        # polar form contributes 2 * v^T M_j U c (char != 2)
        rhs = (pow(2, -1, P) * (target - evaluate(mats, v))) % P
        Aug = np.concatenate([L, rhs.reshape(-1, 1)], axis=1)
        # determinant-less: try solving; solve_mod returns None if inconsistent
        c = solve_mod(L, rhs.reshape(-1, 1))
        if c is None:
            continue
        s = (v + U @ c[:, 0]) % P
        if np.array_equal(evaluate(mats, s), target):
            return s
    raise RuntimeError("forging failed")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect", type=int, default=0, help="collect N seals and fit the public key")
    ap.add_argument("--cache", default="collected_seals.json")
    ap.add_argument("--matrices", default="public_matrices.npy")
    args = ap.parse_args(argv)

    if args.collect:
        desk = Desk()
        pairs = collect(desk, args.collect)
        mats = fit_public(pairs)
        json.dump([{"d": d.tolist(), "s": s.tolist()} for d, s in pairs], open(args.cache, "w"))
        np.save(args.matrices, mats)
        print(f"[+] fitted public key from {len(pairs)} seals -> {args.matrices}")
        desk.close()
        return
    print("Phase 2 (oil subspace recovery) and phase 3 (forge/serve) not yet wired in.",
          file=sys.stderr)


if __name__ == "__main__":
    main()
