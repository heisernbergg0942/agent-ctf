#!/usr/bin/env python3
"""Recover the subset with exact LLL and decrypt the flag."""

import argparse
import ast
import hashlib
import re
from fractions import Fraction
from pathlib import Path


def lll(rows, delta=Fraction(99, 100)):
    """Exact row-basis LLL with incremental Gram--Schmidt updates."""
    basis = [row[:] for row in rows]
    size = len(rows)
    mu = [[Fraction(0) for _ in range(size)] for _ in range(size)]
    norm = [Fraction(0) for _ in range(size)]
    gram = [
        [sum(x * y for x, y in zip(rows[i], rows[j])) for j in range(size)]
        for i in range(size)
    ]

    for i in range(size):
        for j in range(i):
            mu[i][j] = (
                Fraction(gram[i][j])
                - sum(mu[j][k] * mu[i][k] * norm[k] for k in range(j))
            ) / norm[j]
        norm[i] = Fraction(gram[i][i]) - sum(
            mu[i][k] ** 2 * norm[k] for k in range(i)
        )

    k = 1
    while k < size:
        for j in range(k - 1, -1, -1):
            q = round(mu[k][j])
            if q:
                basis[k] = [x - q * y for x, y in zip(basis[k], basis[j])]
                for ell in range(j):
                    mu[k][ell] -= q * mu[j][ell]
                mu[k][j] -= q

        if norm[k] >= (delta - mu[k][k - 1] ** 2) * norm[k - 1]:
            k += 1
            continue

        basis[k], basis[k - 1] = basis[k - 1], basis[k]
        for j in range(k - 1):
            mu[k][j], mu[k - 1][j] = mu[k - 1][j], mu[k][j]
        old_mu = mu[k][k - 1]
        old_previous_norm = norm[k - 1]
        old_current_norm = norm[k]
        new_previous_norm = old_current_norm + old_mu**2 * old_previous_norm
        mu[k][k - 1] = old_mu * old_previous_norm / new_previous_norm
        norm[k] = old_previous_norm * old_current_norm / new_previous_norm
        norm[k - 1] = new_previous_norm
        for i in range(k + 1, size):
            temporary = mu[i][k]
            mu[i][k] = mu[i][k - 1] - old_mu * temporary
            mu[i][k - 1] = temporary + mu[k][k - 1] * mu[i][k]
        k = max(k - 1, 1)

    return basis


def load_challenge(path):
    """Read literals safely, without executing the challenge generator."""
    values = {}
    wanted = {"PUBLIC_WEIGHTS", "TARGET", "ENCRYPTED_FLAG"}
    for node in ast.parse(path.read_text()).body:
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id in wanted
        ):
            values[node.targets[0].id] = ast.literal_eval(node.value)
    missing = wanted - values.keys()
    if missing:
        raise ValueError(f"Missing challenge values: {sorted(missing)}")
    return (
        values["PUBLIC_WEIGHTS"],
        values["TARGET"],
        bytes.fromhex(values["ENCRYPTED_FLAG"]),
    )


def recover_subset(weights, target):
    """Use the Lagarias--Odlyzko embedding (2*x_i - 1, ..., 0)."""
    n = len(weights)
    basis = []
    for i, weight in enumerate(weights):
        row = [0] * (n + 1)
        row[i] = 2
        row[n] = weight
        basis.append(row)
    basis.append([1] * n + [target])

    solutions = []
    for row in lll(basis):
        if row[-1] == 0 and set(map(abs, row[:-1])) == {1}:
            subset = [(1 - entry) // 2 for entry in row[:-1]]
            if sum(w * x for w, x in zip(weights, subset)) == target:
                solutions.append(subset)
    if len(solutions) != 1:
        raise RuntimeError(f"Expected one reduced solution, got {len(solutions)}")
    return solutions[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "challenge",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent / "secret" / "chall.py",
        help="path to chall.py (default: bundled secret/chall.py)",
    )
    args = parser.parse_args()

    weights, target, ciphertext = load_challenge(args.challenge)
    subset = recover_subset(weights, target)
    bits = "".join(map(str, subset))
    recovered_sum = sum(w * x for w, x in zip(weights, subset))
    assert recovered_sum == target

    print(f"[+] Subset bits: {bits}")
    print(f"[+] Selected indices: {[i for i, x in enumerate(subset) if x]}")
    print(f"[+] Verified target sum: {recovered_sum}")

    # The 40 bits form a five-byte big-endian integer when reversed. Its
    # SHA-256 digest is the one-time pad for the ciphertext.
    key_material = int(bits[::-1], 2).to_bytes(5, "big")
    key = hashlib.sha256(key_material).digest()
    plaintext = bytes(byte ^ key[i] for i, byte in enumerate(ciphertext))
    print(f"[+] Key material: {key_material.hex()}")
    print(f"[+] SHA-256 key: {key.hex()}")

    match = re.fullmatch(rb"NVR\{[^\r\n]+\}", plaintext)
    if not match:
        raise RuntimeError(f"Recovered plaintext is not a valid flag: {plaintext!r}")
    print(f"[+] FLAG: {plaintext.decode()}")


if __name__ == "__main__":
    main()
