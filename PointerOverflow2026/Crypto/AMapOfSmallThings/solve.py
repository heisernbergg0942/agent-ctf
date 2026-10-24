#!/usr/bin/env python3
"""Pohlig-Hellman solve for POCTF 2026: A Map of Small Things."""

from math import isqrt

P = 17759930830448937043
ORDER = P + 1  # y^2 = x^3 + x has #E(F_p) = p + 1 for p = 3 (mod 4)
FACTORS = (4, 38603, 121123, 949584469)
G = (2, 2130375071143573863)
Q = (4399157104939810927, 12752289237425068354)
INF = None


def add(left, right):
    if left is INF:
        return right
    if right is INF:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % P == 0:
        return INF
    if left == right:
        slope = (3 * x1 * x1 + 1) * pow(2 * y1, -1, P) % P
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (slope * slope - x1 - x2) % P
    return x3, (slope * (x1 - x3) - y1) % P


def multiply(scalar, point):
    result = INF
    while scalar:
        if scalar & 1:
            result = add(result, point)
        point = add(point, point)
        scalar >>= 1
    return result


def negate(point):
    return INF if point is INF else (point[0], (-point[1]) % P)


def bsgs(base, target, order):
    """Find x such that target = x * base in a subgroup of known order."""
    width = isqrt(order) + 1
    table = {}
    point = INF
    for j in range(width):
        table.setdefault(point, j)
        point = add(point, base)

    giant_step = negate(multiply(width, base))
    point = target
    for i in range(width + 1):
        if point in table:
            candidate = i * width + table[point]
            if candidate < order:
                return candidate
        point = add(point, giant_step)
    raise ValueError("discrete log not found")


def crt(residues, moduli):
    total = 0
    modulus = 1
    for value in moduli:
        modulus *= value
    for residue, value in zip(residues, moduli):
        partial = modulus // value
        total += residue * partial * pow(partial, -1, value)
    return total % modulus


def main():
    residues = []
    for factor in FACTORS:
        base = multiply(ORDER // factor, G)
        target = multiply(ORDER // factor, Q)
        residue = bsgs(base, target, factor)
        print(f"[+] k mod {factor} = {residue}")
        residues.append(residue)

    key = crt(residues, FACTORS)
    assert multiply(key, G) == Q
    print(f"[+] Private key: {key}")
    print(f"[+] FLAG: POCTF{{{key}}}")


if __name__ == "__main__":
    main()
