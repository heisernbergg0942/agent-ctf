#!/usr/bin/env python3
"""Solver for MPTC 'Senpai Notice Me'.

Usage:
    python3 solve.py [./senpai]
"""
from __future__ import annotations

import hashlib
import struct
import sys
from pathlib import Path

EXPECTED_SHA256 = "430f3265db28aaa7239050659b382fd4aa2b09e420e3dafa0035d825e38fc09b"
N = 26
ROUNDS = 5


def unpack_u32(data: bytes) -> list[int]:
    if len(data) % 4:
        raise ValueError("table length is not a multiple of four")
    return list(struct.unpack(f"<{len(data) // 4}I", data))


def extract_tables(binary: bytes) -> tuple[list[int], list[int], list[int], list[int]]:
    """Recover the four runtime tables from their compiler-emitted fragments."""
    if len(binary) < 0x7730:
        raise ValueError("binary is too small")

    # Runtime .bss destinations:
    #   0x9ac0: round masks (5 * 26 uint32)
    #   0x9cd0: rotation seeds (5 uint32)
    #   0x9d00: final target (26 uint32)
    #   0x9d80: 256-entry substitution table
    mask_raw = binary[0x66E0:0x68E0] + binary[0x7720:0x7728]
    rot_raw = binary[0x68E0:0x68F0] + binary[0x4007:0x400B]
    target_raw = binary[0x6CF0:0x6D50] + binary[0x7728:0x7730]
    sbox_raw = binary[0x68F0:0x6CF0]

    mask_table = unpack_u32(mask_raw)
    rotation_table = unpack_u32(rot_raw)
    target_table = unpack_u32(target_raw)
    sbox_table = unpack_u32(sbox_raw)

    if not (
        len(mask_table) == ROUNDS * N
        and len(rotation_table) == ROUNDS
        and len(target_table) == N
        and len(sbox_table) == 256
    ):
        raise ValueError("unexpected extracted table dimensions")

    return mask_table, rotation_table, target_table, sbox_table


def recover_flag(binary: bytes) -> bytes:
    mask_table, rotation_table, target_table, sbox_table = extract_tables(binary)

    # Forward S-box used by the VM:
    #     y = (-79 * SBOX[x] - 191) mod 256
    forward_sbox = [(-79 * value - 191) & 0xFF for value in sbox_table]
    if len(set(forward_sbox)) != 256:
        raise ValueError("substitution is not invertible")
    inverse_sbox = {value: index for index, value in enumerate(forward_sbox)}

    # The final verifier expects these 26 transformed bytes.
    state = [(67 * value - 65) & 0xFF for value in target_table]

    for round_index in range(ROUNDS - 1, -1, -1):
        # Undo per-position XOR mask.
        state = [
            value ^ ((57 * mask_table[round_index * N + i] - 2) & 0xFF)
            for i, value in enumerate(state)
        ]

        # Forward rotation: out[i] = in[(i + rotation) % N].
        rotation = ((107 * rotation_table[round_index] - 227) & 0xFF) % N
        unrotated = [0] * N
        for i, value in enumerate(state):
            unrotated[(i + rotation) % N] = value
        state = unrotated

        # Undo the right-to-left cumulative addition:
        #     out[25] = in[25]
        #     out[i]  = in[i] + out[i+1]
        before_suffix = [0] * N
        before_suffix[-1] = state[-1]
        for i in range(N - 2, -1, -1):
            before_suffix[i] = (state[i] - state[i + 1]) & 0xFF
        state = before_suffix

        # Undo the left-to-right cumulative addition:
        #     out[0] = in[0]
        #     out[i] = in[i] + out[i-1]
        before_prefix = [0] * N
        before_prefix[0] = state[0]
        for i in range(1, N):
            before_prefix[i] = (state[i] - state[i - 1]) & 0xFF
        state = before_prefix

        # Undo the byte substitution.
        state = [inverse_sbox[value] for value in state]

    return bytes(state)


def main() -> int:
    binary_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("senpai")
    try:
        binary = binary_path.read_bytes()
    except OSError as exc:
        print(f"[-] Could not read {binary_path}: {exc}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(binary).hexdigest()
    if digest != EXPECTED_SHA256:
        print(
            f"[!] SHA-256 differs from the analyzed binary:\n"
            f"    expected {EXPECTED_SHA256}\n"
            f"    got      {digest}",
            file=sys.stderr,
        )

    try:
        flag = recover_flag(binary)
        decoded = flag.decode("ascii")
    except (ValueError, KeyError, UnicodeDecodeError, struct.error) as exc:
        print(f"[-] Solver failed: {exc}", file=sys.stderr)
        return 1

    if not (decoded.startswith("MPTC{") and decoded.endswith("}")):
        print(f"[-] Recovered text has an unexpected format: {decoded!r}", file=sys.stderr)
        return 1

    print(f"[+] FLAG: {decoded}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())