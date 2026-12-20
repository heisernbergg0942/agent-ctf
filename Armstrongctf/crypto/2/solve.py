#!/usr/bin/env python3
"""Forge the committed AES-GCM ticket from two nonce-reused captures."""

import hashlib
import json
from pathlib import Path

from dispatch_service import VERIFICATION_DIGEST, verify_ticket
from gf2p128 import ONE_INT, gf_inv, gf_mult


def trim(poly: list[int]) -> list[int]:
    """Remove high-degree zero coefficients (coefficients are low-to-high)."""
    while poly and poly[-1] == 0:
        poly.pop()
    return poly


def poly_add(left: list[int], right: list[int]) -> list[int]:
    return trim([
        (left[index] if index < len(left) else 0)
        ^ (right[index] if index < len(right) else 0)
        for index in range(max(len(left), len(right)))
    ])


def poly_mul(left: list[int], right: list[int]) -> list[int]:
    result = [0] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            result[i + j] ^= gf_mult(x, y)
    return trim(result)


def poly_divmod(numerator: list[int], denominator: list[int]) -> tuple[list[int], list[int]]:
    numerator = trim(numerator[:])
    denominator = trim(denominator[:])
    quotient = [0] * max(1, len(numerator) - len(denominator) + 1)
    inv_lead = gf_inv(denominator[-1])
    while numerator and len(numerator) >= len(denominator):
        degree = len(numerator) - len(denominator)
        factor = gf_mult(numerator[-1], inv_lead)
        quotient[degree] = factor
        for i, coefficient in enumerate(denominator):
            numerator[i + degree] ^= gf_mult(factor, coefficient)
        trim(numerator)
    return trim(quotient), numerator


def poly_mod(poly: list[int], modulus: list[int]) -> list[int]:
    return poly_divmod(poly, modulus)[1]


def poly_square_mod(poly: list[int], modulus: list[int]) -> list[int]:
    return poly_mod(poly_mul(poly, poly), modulus)


def poly_monic(poly: list[int]) -> list[int]:
    inv_lead = gf_inv(poly[-1])
    return trim([gf_mult(coefficient, inv_lead) for coefficient in poly])


def poly_gcd(left: list[int], right: list[int]) -> list[int]:
    while right:
        left, right = right, poly_mod(left, right)
    return poly_monic(left)


def blocks(ciphertext: bytes) -> list[int]:
    padded = ciphertext + b"\x00" * (-len(ciphertext) % 16)
    return [int.from_bytes(padded[i : i + 16], "big") for i in range(0, len(padded), 16)]


def ghash(h: int, ciphertext: bytes) -> int:
    accumulator = 0
    for block in blocks(ciphertext):
        accumulator = gf_mult(accumulator ^ block, h)
    length_block = (0).to_bytes(8, "big") + (8 * len(ciphertext)).to_bytes(8, "big")
    return gf_mult(accumulator ^ int.from_bytes(length_block, "big"), h)


def recover_ghash_key(ciphertext1: bytes, tag1: int, ciphertext2: bytes, tag2: int) -> int:
    """Recover H from equal-length GCM messages encrypted under a reused nonce."""
    differences = [a ^ b for a, b in zip(blocks(ciphertext1), blocks(ciphertext2))]
    # Equal lengths cancel the final GHASH length block.  For five ciphertext
    # blocks: ΔT = ΔC0 H^6 + ... + ΔC4 H^2.
    relation = [tag1 ^ tag2, 0, *reversed(differences)]
    relation = poly_monic(relation)

    # gcd(f(X), X^(2^128)-X) isolates the factors whose roots lie in GF(2^128).
    x = [0, ONE_INT]
    frobenius = x
    for _ in range(128):
        frobenius = poly_square_mod(frobenius, relation)
    linear_part = poly_gcd(relation, poly_add(frobenius, x))
    if len(linear_part) != 2:
        raise ValueError("capture relation did not produce a unique GHASH key")
    return gf_mult(linear_part[0], gf_inv(linear_part[1]))


def main() -> None:
    capture_path = Path(__file__).with_name("intercepted_tickets.json")
    data = json.loads(capture_path.read_text())
    ticket1, ticket2 = data["ticket1"], data["ticket2"]
    ciphertext1 = bytes.fromhex(ticket1["ciphertext"])
    ciphertext2 = bytes.fromhex(ticket2["ciphertext"])
    tag1, tag2 = int(ticket1["tag"], 16), int(ticket2["tag"], 16)

    h = recover_ghash_key(ciphertext1, tag1, ciphertext2, tag2)
    keystream = bytes(a ^ b for a, b in zip(ciphertext1, ticket1["plaintext"].encode()))
    target = data["target_command"].encode()
    forged_ciphertext = bytes(a ^ b for a, b in zip(target, keystream))

    # Tags sharing a nonce have the same E_K(J0) mask.
    tag_mask = tag1 ^ ghash(h, ciphertext1)
    forged_tag = tag_mask ^ ghash(h, forged_ciphertext)
    forged_tag_bytes = forged_tag.to_bytes(16, "big")
    if hashlib.sha256(forged_ciphertext + forged_tag_bytes).hexdigest() != VERIFICATION_DIGEST:
        raise SystemExit("forged pair does not match the service commitment")

    result = verify_ticket(forged_ciphertext.hex(), forged_tag_bytes.hex())
    if result["status"] != "SUCCESS":
        raise SystemExit(result)

    print(f"[+] Recovered GHASH key: {h:032x}")
    print(f"[+] Forged ciphertext: {forged_ciphertext.hex()}")
    print(f"[+] Forged tag: {forged_tag_bytes.hex()}")
    print(f"[+] FLAG: {result['flag']}")


if __name__ == "__main__":
    main()
