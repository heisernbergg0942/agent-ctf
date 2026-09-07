#!/usr/bin/env python3
"""
Solver for the "Stonks" reverse challenge.

Usage:
    python3 solve.py ./portfolio_stonk
"""

from __future__ import annotations

import argparse
from pathlib import Path


SUCCESS_STRING = b"\n  STONKS. to the moon. she really went up."
BLOB_SIZE = 256 + (8 * 15) + 30
HALF_SIZE = 15
ROUNDS = 8


def extract_constants(binary: bytes) -> tuple[bytes, list[bytes], bytes]:
    success_offset = binary.find(SUCCESS_STRING)
    if success_offset < 0:
        raise ValueError("Could not locate the success string in the binary")

    blob_offset = success_offset - BLOB_SIZE
    if blob_offset < 0:
        raise ValueError("Constant blob would begin before the start of the file")

    blob = binary[blob_offset:success_offset]
    if len(blob) != BLOB_SIZE:
        raise ValueError("Truncated constant blob")

    sbox = blob[:256]
    round_key_blob = blob[256:256 + ROUNDS * HALF_SIZE]
    target = blob[256 + ROUNDS * HALF_SIZE:]

    if set(sbox) != set(range(256)):
        raise ValueError("Recovered S-box is not a permutation of 0..255")
    if len(target) != 2 * HALF_SIZE:
        raise ValueError("Unexpected target length")

    round_keys = [
        round_key_blob[i * HALF_SIZE:(i + 1) * HALF_SIZE]
        for i in range(ROUNDS)
    ]
    return sbox, round_keys, target


def round_function(right: bytes, key: bytes, sbox: bytes) -> bytes:
    """Reproduce the 15-byte round function used by the verifier."""
    state = [sbox[value] for value in right]

    # Forward cumulative addition, modulo 256.
    for i in range(1, HALF_SIZE):
        state[i] = (state[i] + state[i - 1]) & 0xFF

    # Backward cumulative addition, modulo 256.
    for i in range(HALF_SIZE - 2, -1, -1):
        state[i] = (state[i] + state[i + 1]) & 0xFF

    return bytes(value ^ key_byte for value, key_byte in zip(state, key))


def encrypt(plaintext: bytes, sbox: bytes, round_keys: list[bytes]) -> bytes:
    if len(plaintext) != 2 * HALF_SIZE:
        raise ValueError("Plaintext must be exactly 30 bytes")

    left = plaintext[:HALF_SIZE]
    right = plaintext[HALF_SIZE:]

    for key in round_keys:
        f = round_function(right, key, sbox)
        left, right = right, bytes(a ^ b for a, b in zip(left, f))

    return left + right


def decrypt(ciphertext: bytes, sbox: bytes, round_keys: list[bytes]) -> bytes:
    if len(ciphertext) != 2 * HALF_SIZE:
        raise ValueError("Ciphertext must be exactly 30 bytes")

    left = ciphertext[:HALF_SIZE]
    right = ciphertext[HALF_SIZE:]

    # Inverse of one Feistel round:
    #   L' = R
    #   R' = L XOR F(R, K)
    # therefore:
    #   R = L'
    #   L = R' XOR F(L', K)
    for key in reversed(round_keys):
        old_left = bytes(
            a ^ b for a, b in zip(right, round_function(left, key, sbox))
        )
        old_right = left
        left, right = old_left, old_right

    return left + right


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", type=Path, help="Path to portfolio_stonk")
    args = parser.parse_args()

    binary = args.binary.read_bytes()
    sbox, round_keys, target = extract_constants(binary)
    flag_bytes = decrypt(target, sbox, round_keys)

    # Re-encrypt before trusting the result.
    if encrypt(flag_bytes, sbox, round_keys) != target:
        raise RuntimeError("Round-trip verification failed")

    try:
        flag = flag_bytes.decode("ascii")
    except UnicodeDecodeError as exc:
        raise RuntimeError(f"Recovered value is not ASCII: {flag_bytes.hex()}") from exc

    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

