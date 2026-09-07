---
title: "MSS_ADVANCE Revenge"
ctf: "PicoCTF"
date: 2026-08-06
category: crypto
difficulty: medium
points: N/A
flag_format: "picoCTF{...}"
author: "lysophavin18"
---

# MSS_ADVANCE Revenge

## Summary

The challenge gives 20 evaluations of a degree-29 polynomial over a 1024-bit prime, but the 30 coefficients form a SHA-256 chain — each is `SHA-256(previous)`, bounding all coefficients to ≤256 bits. This strong bound turns the underdetermined linear system into a closest-vector problem (CVP) in a 30-dimensional lattice. Reducing the kernel lattice with LLL and applying Babai nearest-plane recovers the full coefficient vector; the first coefficient is the AES-256-CBC key.

## Solution

### Step 1: Recover coefficients via lattice CVP

The polynomial is evaluated via Horner's rule, so coefficient `c[j]` multiplies `x^(29-j)`. For each of the 20 public points `(x_i, y_i)`:

```
∑ c[j] * x_i^(29-j) ≡ y_i  (mod p)
```

This is 20 equations in 30 unknowns — underdetermined over the field, but every `c[j] ∈ [0, 2^256)` (SHA-256 digests) while `p ≈ 2^1024`. The true coefficient vector is uniquely short.

We construct the **kernel lattice** of `A*c ≡ 0 (mod p)` (30 dimensions, determinant `p^20`), find any particular solution `c0`, and use **Babai nearest-plane** to locate the closest lattice point to `-c0`. The recovered vector satisfies both the modular system and the SHA-256 chain constraint.

```python
#!/usr/bin/env python3
"""Recover the bounded polynomial coefficients and decrypt the flag."""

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
    matrix = [
        [pow(x, COEFFICIENTS - 1 - j, p) for j in range(COEFFICIENTS)]
        for x, _ in pairs
    ]
    target = [y for _, y in pairs]
    left = [row[:EQUATIONS] for row in matrix]
    right = [row[EQUATIONS:] for row in matrix]

    # c_left = particular + relation * c_right (mod p)
    particular = solve_linear(left, target, p)
    relations = []
    for column in range(COEFFICIENTS - EQUATIONS):
        rhs = [-right[row][column] for row in range(EQUATIONS)]
        relations.append(solve_linear(left, rhs, p))

    # Build the 30-dim lattice: p*e_i for the first 20 coords + 10 relation vectors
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

    # Verify against public shares
    if not all(
        sum(matrix[i][j] * coefficients[j] for j in range(COEFFICIENTS)) % p
        == target[i]
        for i in range(EQUATIONS)
    ):
        raise ValueError("recovered vector does not satisfy the public shares")

    # Verify SHA-256 chain
    for i in range(COEFFICIENTS - 1):
        expected = bytes_to_long(hashlib.sha256(long_to_bytes(coefficients[i])).digest())
        if coefficients[i + 1] != expected:
            raise ValueError("recovered coefficients do not form the SHA-256 chain")
    return coefficients


def main():
    p, pairs, enc_flag = load_output(Path("output.txt"))
    coefficients = recover_coefficients(p, pairs)
    key = long_to_bytes(coefficients[0], 32)
    iv, ciphertext = map(bytes.fromhex, enc_flag)
    flag = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ciphertext), 16)
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
```

### Step 2: Verify the SHA-256 chain and decrypt

After Babai returns the short vector, we verify that the recovered coefficients satisfy both the modular equations and the SHA-256 chain (`c[i+1] = SHA-256(c[i])`). Once confirmed, `c[0]` is the 32-byte `MASTER_KEY`. The flag is AES-256-CBC encrypted with a null IV — decrypting yields the plaintext.

## Flag

```
picoCTF{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}
```
