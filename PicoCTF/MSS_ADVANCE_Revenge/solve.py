#!/usr/bin/env python3
"""Recover the bounded polynomial coefficients and decrypt the flag."""

import argparse
import ast
import hashlib
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from Crypto.Util.number import bytes_to_long, long_to_bytes
from fpylll import CVP, IntegerMatrix, LLL


COEFFICIENTS = 30
EQUATIONS = 20


def load_output(path: Path):
    values = {}
    for line in path.read_text().splitlines():
        name, value = line.split(" = ", 1)
        values[name] = ast.literal_eval(value)
    return values["p"], values["pairs"], values["enc_flag"]


def solve_linear(matrix, rhs, modulus):
    """Solve a square linear system modulo the prime modulus."""
    n = len(matrix)
    aug = [
        [value % modulus for value in row] + [rhs[i] % modulus]
        for i, row in enumerate(matrix)
    ]

    for col in range(n):
        pivot = next(row for row in range(col, n) if aug[row][col])
        aug[col], aug[pivot] = aug[pivot], aug[col]
        inverse = pow(aug[col][col], -1, modulus)
        aug[col] = [(value * inverse) % modulus for value in aug[col]]

        for row in range(n):
            if row == col or not aug[row][col]:
                continue
            factor = aug[row][col]
            aug[row] = [
                (left - factor * right) % modulus
                for left, right in zip(aug[row], aug[col])
            ]

    return [aug[row][-1] for row in range(n)]


def recover_coefficients(p, pairs):
    # Horner's rule means coefficient j multiplies x^(29-j).
    matrix = [
        [pow(x, COEFFICIENTS - 1 - j, p) for j in range(COEFFICIENTS)]
        for x, _ in pairs
    ]
    target = [y for _, y in pairs]
    left = [row[:EQUATIONS] for row in matrix]
    right = [row[EQUATIONS:] for row in matrix]

    # c_left = particular + relation*c_right (mod p).
    particular = solve_linear(left, target, p)
    relations = []
    for column in range(COEFFICIENTS - EQUATIONS):
        rhs = [-right[row][column] for row in range(EQUATIONS)]
        relations.append(solve_linear(left, rhs, p))

    # This 30-dimensional lattice contains every homogeneous solution.
    # The wanted affine solution has all coordinates below 2^256, whereas
    # p is 1024 bits, making it exceptionally close to the origin.
    basis = IntegerMatrix(COEFFICIENTS, COEFFICIENTS)
    for row in range(EQUATIONS):
        basis[row, row] = p
    for tail, relation in enumerate(relations):
        row = EQUATIONS + tail
        for col, value in enumerate(relation):
            basis[row, col] = value
        basis[row, EQUATIONS + tail] = 1

    LLL.reduction(basis)
    nearest = CVP.babai(basis, [-value for value in particular] + [0] * 10)
    coefficients = [
        int(nearest[i]) + (particular[i] if i < EQUATIONS else 0)
        for i in range(COEFFICIENTS)
    ]

    if not all(
        sum(matrix[i][j] * coefficients[j] for j in range(COEFFICIENTS)) % p
        == target[i]
        for i in range(EQUATIONS)
    ):
        raise ValueError("recovered vector does not satisfy the public shares")

    for i in range(COEFFICIENTS - 1):
        expected = bytes_to_long(hashlib.sha256(long_to_bytes(coefficients[i])).digest())
        if coefficients[i + 1] != expected:
            raise ValueError("recovered coefficients do not form the SHA-256 chain")
    return coefficients


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("output.txt"),
        help="challenge output file (default: output.txt beside this script)",
    )
    args = parser.parse_args()

    p, pairs, enc_flag = load_output(args.output)
    coefficients = recover_coefficients(p, pairs)
    key = long_to_bytes(coefficients[0], 32)
    iv, ciphertext = map(bytes.fromhex, enc_flag)
    flag = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ciphertext), 16)
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
