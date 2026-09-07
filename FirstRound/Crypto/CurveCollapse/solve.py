#!/usr/bin/env python3
import ast
import hashlib
import re
from pathlib import Path
from sympy import factorint
from sympy.ntheory.modular import crt


def parse_values(path: Path):
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        name, value = line.split("=", 1)
        values[name] = value.strip() if name == "enc_flag" else ast.literal_eval(value)
    return values


def main():
    path = Path(__file__).resolve().parent / "val.txt"
    values = parse_values(path)

    p = values["p"]
    coeffs = values["f_coeffs"]
    gu, gv = values["G_u"], values["G_v"]
    qu, qv = values["Q_u"], values["Q_v"]
    ciphertext = bytes.fromhex(values["enc_flag"])

    a = coeffs[6]
    shift = (-coeffs[5] * pow(6 * a, -1, p)) % p

    # Verify f(x) = 1 + a * (x - shift)^6.
    for x in range(8):
        lhs = sum(c * pow(x, i, p) for i, c in enumerate(coeffs)) % p
        rhs = (1 + a * pow((x - shift) % p, 6, p)) % p
        if lhs != rhs:
            raise ValueError("Curve does not have the expected collapsed form")

    # The quotient map is (x, y) -> (X, Y) = ((x-shift)^2, y),
    # landing on E: Y^2 = a*X^3 + 1.
    def ec_add(P, Q):
        if P is None:
            return Q
        if Q is None:
            return P

        x1, y1 = P
        x2, y2 = Q

        if x1 == x2:
            if (y1 + y2) % p == 0:
                return None
            slope = (3 * a * x1 * x1 * pow(2 * y1, -1, p)) % p
        else:
            slope = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p

        x3 = (slope * slope * pow(a, -1, p) - x1 - x2) % p
        y3 = (-y1 - slope * (x3 - x1)) % p
        return x3, y3

    def ec_neg(P):
        return None if P is None else (P[0], (-P[1]) % p)

    def ec_mul(k, P):
        if k < 0:
            return ec_mul(-k, ec_neg(P))
        result = None
        while k:
            if k & 1:
                result = ec_add(result, P)
            P = ec_add(P, P)
            k >>= 1
        return result

    # Map G, whose Mumford u is linear.
    gx = (-gu[0]) % p
    gy = gv[0] % p
    G = (pow((gx - shift) % p, 2, p), gy)

    # Q has quadratic u with nonsquare discriminant. Work in Fp[t]/(t^2-D)
    # and add the two conjugate image points; their sum lies in Fp.
    D = (qu[1] * qu[1] - 4 * qu[0]) % p

    class Fp2:
        __slots__ = ("r", "s")

        def __init__(self, r=0, s=0):
            self.r = r % p
            self.s = s % p

        @staticmethod
        def cast(value):
            return value if isinstance(value, Fp2) else Fp2(value)

        def __add__(self, other):
            other = self.cast(other)
            return Fp2(self.r + other.r, self.s + other.s)

        __radd__ = __add__

        def __neg__(self):
            return Fp2(-self.r, -self.s)

        def __sub__(self, other):
            return self + (-self.cast(other))

        def __rsub__(self, other):
            return self.cast(other) - self

        def __mul__(self, other):
            other = self.cast(other)
            return Fp2(
                self.r * other.r + self.s * other.s * D,
                self.r * other.s + self.s * other.r,
            )

        __rmul__ = __mul__

        def inverse(self):
            denominator = (self.r * self.r - D * self.s * self.s) % p
            inverse_denominator = pow(denominator, -1, p)
            return Fp2(self.r * inverse_denominator, -self.s * inverse_denominator)

        def __truediv__(self, other):
            return self * self.cast(other).inverse()

        def __eq__(self, other):
            other = self.cast(other)
            return self.r == other.r and self.s == other.s

    def ec_add_fp2(P, Q):
        if P is None:
            return Q
        if Q is None:
            return P

        x1, y1 = P
        x2, y2 = Q

        if x1 == x2:
            if y1 + y2 == Fp2(0):
                return None
            slope = (3 * a * x1 * x1) / (2 * y1)
        else:
            slope = (y2 - y1) / (x2 - x1)

        x3 = slope * slope / a - x1 - x2
        y3 = -y1 - slope * (x3 - x1)
        return x3, y3

    inv2 = pow(2, -1, p)
    t = Fp2(0, 1)
    root1 = (Fp2(-qu[1]) + t) * inv2
    root2 = (Fp2(-qu[1]) - t) * inv2

    y1 = Fp2(qv[0]) + Fp2(qv[1]) * root1
    y2 = Fp2(qv[0]) + Fp2(qv[1]) * root2

    P1 = ((root1 - shift) * (root1 - shift), y1)
    P2 = ((root2 - shift) * (root2 - shift), y2)
    Q2 = ec_add_fp2(P1, P2)

    if Q2[0].s != 0 or Q2[1].s != 0:
        raise ValueError("Projected Q did not descend to Fp")

    Q = (Q2[0].r, Q2[1].r)

    group_order = p + 1
    order_G = group_order
    for prime, exponent in factorint(group_order).items():
        for _ in range(exponent):
            if ec_mul(order_G // prime, G) is None:
                order_G //= prime
            else:
                break

    def small_dlog(base, target, prime):
        current = None
        for digit in range(prime):
            if current == target:
                return digit
            current = ec_add(current, base)
        raise ValueError("Pohlig-Hellman digit not found")

    residues = []
    moduli = []

    for prime, exponent in factorint(order_G).items():
        residue = 0
        base = ec_mul(order_G // prime, G)

        for j in range(exponent):
            adjusted = ec_add(Q, ec_neg(ec_mul(residue, G)))
            target = ec_mul(order_G // (prime ** (j + 1)), adjusted)
            digit = small_dlog(base, target, prime)
            residue += digit * (prime ** j)

        modulus = prime ** exponent
        residues.append(residue)
        moduli.append(modulus)

    scalar_mod_order = int(crt(moduli, residues)[0] % order_G)

    if ec_mul(scalar_mod_order, G) != Q:
        raise ValueError("Recovered scalar does not reproduce Q")

    # The projection loses a small cofactor. Try each lift and use the
    # challenge's SHA-256(decimal scalar) XOR construction.
    lift_count = group_order // order_G

    for lift in range(lift_count):
        scalar = scalar_mod_order + lift * order_G
        key_stream = hashlib.sha256(str(scalar).encode()).digest()
        plaintext = bytes(c ^ k for c, k in zip(ciphertext, key_stream))
        match = re.fullmatch(rb"MPTC\{[^}]+\}", plaintext)
        if match:
            print(f"[+] shift: {shift}")
            print(f"[+] projected order: {order_G}")
            print(f"[+] scalar: {scalar}")
            print(f"[+] FLAG: {plaintext.decode()}")
            return

    raise ValueError("No valid flag found among scalar lifts")


if __name__ == "__main__":
    main()
