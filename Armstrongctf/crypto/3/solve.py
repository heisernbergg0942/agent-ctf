#!/usr/bin/env python3
"""Recover Echo-LWE's biased ternary secret with LLL and decrypt the payload."""

import argparse
import json
from pathlib import Path

import numpy as np
from sympy import Matrix

from echo_kem import decaps, decrypt_flag, derive_aes_key


def centered(value: int, modulus: int) -> int:
    """Map a residue to its signed representative."""
    value %= modulus
    return value - modulus if value > modulus // 2 else value


def babai_nearest_plane(basis: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Return a closest lattice vector for a row-basis using Babai's algorithm."""
    orthogonal = np.zeros_like(basis, dtype=np.float64)
    for i, vector in enumerate(basis):
        orthogonal[i] = vector
        for j in range(i):
            orthogonal[i] -= (
                np.dot(vector, orthogonal[j]) / np.dot(orthogonal[j], orthogonal[j])
            ) * orthogonal[j]

    residual = target.astype(np.float64)
    for i in range(len(basis) - 1, -1, -1):
        coefficient = round(np.dot(residual, orthogonal[i]) / np.dot(orthogonal[i], orthogonal[i]))
        residual -= coefficient * basis[i]
    return target - residual


def recover_centered_secret(a: np.ndarray, b: np.ndarray, q: int, bias: int) -> np.ndarray:
    """Solve b - bias*A*1 = A*x + e for the ternary vector x."""
    rows, columns = a.shape
    b_unbiased = np.array(
        [(int(value) - bias * sum(map(int, row))) % q for value, row in zip(b, a)],
        dtype=np.int64,
    )

    # Row lattice [ I | A^T ; 0 | qI ].  A close vector to (0 || b') has
    # first coordinates x and final coordinates A*x + q*z, leaving e small.
    lattice = np.zeros((columns + rows, columns + rows), dtype=object)
    lattice[:columns, :columns] = np.eye(columns, dtype=object)
    lattice[:columns, columns:] = a.T
    lattice[columns:, columns:] = q * np.eye(rows, dtype=object)
    reduced = np.array(Matrix(lattice.tolist()).lll(delta=0.75).tolist(), dtype=np.float64)

    target = np.concatenate((np.zeros(columns), b_unbiased.astype(np.float64)))
    close_vector = babai_nearest_plane(reduced, target)
    secret = np.rint(close_vector[:columns]).astype(np.int64)
    residuals = np.array([centered(value, q) for value in a.dot(secret) - b_unbiased])
    if not np.all(np.isin(secret, [-1, 0, 1])) or np.max(np.abs(residuals)) > 2:
        raise ValueError("LLL/Babai candidate fails the bounded-LWE constraints")
    return secret


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "capture",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("public_data.json"),
    )
    args = parser.parse_args()
    data = json.loads(args.capture.read_text())

    params = data["params"]
    q, bias = params["q"], params["bias"]
    a = np.array(data["public_key"]["A"], dtype=np.int64)
    b = np.array(data["public_key"]["b"], dtype=np.int64)
    secret_offset = recover_centered_secret(a, b, q, bias)
    private_key = secret_offset + bias

    ciphertext = data["ciphertext"]
    shared_secret = decaps(
        private_key,
        np.array(ciphertext["C1"], dtype=np.int64),
        np.array(ciphertext["c2"], dtype=np.int64),
    )
    flag = decrypt_flag(derive_aes_key(shared_secret), data["encrypted_flag"])

    print(f"[+] Recovered centered secret: {secret_offset.tolist()}")
    print(f"[+] Shared secret: {shared_secret.hex()}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
