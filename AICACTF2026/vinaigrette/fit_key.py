#!/usr/bin/env python3
"""Correctly recover the public UOV key D(s) = (s^T M_j s) from collected seals.

Fix vs. old solve.py: the design column for a<b is s_a*s_b, which in the
symmetric-matrix representation receives a factor 2, so M[a,b] = coeff/2.
"""
import json
import numpy as np

P = 13
N = 56
M = 24
MON = [(i, j) for i in range(N) for j in range(i, N)]  # 1596


def solve_mod(A, B, p=P):
    A = A.copy() % p
    B = B.copy() % p
    A = np.concatenate([A, B], axis=1).astype(np.int64)
    ncol = B.shape[1]
    ncolA = A.shape[1] - ncol
    piv = []
    r = 0
    for c in range(ncolA):
        nz = np.nonzero(A[r:, c])[0]
        if not len(nz):
            continue
        i = r + nz[0]
        if i != r:
            A[[r, i]] = A[[i, r]]
        iv = pow(int(A[r, c]), -1, p)
        A[r] = (A[r] * iv) % p
        idx = np.nonzero(A[:, c])[0]
        idx = idx[idx != r]
        if len(idx):
            A[idx] = (A[idx] - np.outer(A[idx, c], A[r])) % p
        piv.append(c)
        r += 1
        if r == A.shape[0]:
            break
    # consistency of leftover rows
    for rr in range(r, A.shape[0]):
        if np.any(A[rr, ncolA:] != 0):
            raise RuntimeError("inconsistent system")
    X = np.zeros((ncolA, ncol), dtype=np.int64)
    for k in range(len(piv) - 1, -1, -1):
        c = piv[k]
        row = k
        X[c] = (A[row, ncolA:] - A[row, :ncolA] @ X) % p
    return X


def design(seals):
    X = np.asarray(seals, dtype=np.int64) % P
    cols = [X[:, i] * X[:, j] for i, j in MON]
    cols += [X[:, i] for i in range(N)]
    cols.append(np.ones(len(X), dtype=np.int64))
    return np.stack(cols, axis=1) % P


def build_mats(X):
    inv2 = pow(2, -1, P)
    mats = np.zeros((M, N, N), dtype=np.int64)
    t = 0
    for (a, b) in MON:
        c = X[t] % P
        if a == b:
            mats[:, a, a] = (mats[:, a, a] + c) % P
        else:
            cc = (c * inv2) % P
            mats[:, a, b] = (mats[:, a, b] + cc) % P
            mats[:, b, a] = (mats[:, b, a] + cc) % P
        t += 1
    lin = X[t:t + N] % P
    const = X[t + N] % P
    return mats, lin, const


def evaluate(mats, s):
    s = np.asarray(s, dtype=np.int64) % P
    return np.array([int(s @ mats[j] @ s % P) for j in range(M)]) % P


def main():
    d = json.load(open("collected_seals.json"))["data"]
    S = [it["s"] for it in d]
    Dg = np.array([it["d"] for it in d], dtype=np.int64) % P
    A = design(S)
    X = solve_mod(A, Dg)
    mats, lin, const = build_mats(X)
    print("linear coeff nonzero:", int(np.count_nonzero(lin)))
    print("const coeff nonzero:", int(np.count_nonzero(const)))
    pred = (A @ X) % P
    print("design-based fit all match:", np.array_equal(pred, Dg))
    bad = sum(0 if np.array_equal(evaluate(mats, S[i]), Dg[i]) else 1 for i in range(len(S)))
    print("matrix-eval mismatches:", bad, "/", len(S))
    np.save("public_matrices_fixed.npy", mats)
    print("saved public_matrices_fixed.npy")


if __name__ == "__main__":
    main()
