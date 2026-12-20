#!/usr/bin/env python3
"""Recover the HydraPulse LCG parameters and decrypt the emergency telemetry."""

import argparse
import json
import re
from pathlib import Path


MODULUS = 1 << 64
FLAG_RE = re.compile(rb"AJCCBC\{[^}]+\}")


def xor(left: bytes, right: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(left, right))


def recover_lcg(states: list[int]) -> tuple[int, int]:
    """Recover a and c from consecutive 64-bit LCG outputs."""
    for index in range(len(states) - 2):
        delta = (states[index + 1] - states[index]) % MODULUS
        if delta & 1:  # Only odd values are invertible modulo 2^64.
            next_delta = (states[index + 2] - states[index + 1]) % MODULUS
            a = (next_delta * pow(delta, -1, MODULUS)) % MODULUS
            c = (states[index + 1] - a * states[index]) % MODULUS
            if all(
                states[i + 1] == (a * states[i] + c) % MODULUS
                for i in range(len(states) - 1)
            ):
                return a, c
    raise ValueError("no invertible consecutive state difference recovered")


def decrypt(capture_path: Path) -> tuple[bytes, int, int]:
    data = json.loads(capture_path.read_text())
    routine = data["routine_packets"]
    states = [
        int.from_bytes(
            xor(bytes.fromhex(packet["ciphertext_hex"]), packet["plaintext"].encode()),
            "little",
        )
        for packet in routine
    ]
    a, c = recover_lcg(states)

    ciphertext = bytes.fromhex(data["emergency_packet"]["ciphertext_hex"])
    state = states[-1]
    stream = bytearray()
    while len(stream) < len(ciphertext):
        state = (a * state + c) % MODULUS
        stream.extend(state.to_bytes(8, "little"))
    return xor(ciphertext, stream), a, c


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "capture",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("telemetry_capture.json"),
    )
    args = parser.parse_args()

    plaintext, a, c = decrypt(args.capture)
    flag = FLAG_RE.search(plaintext)
    if not flag:
        raise SystemExit("flag format not found in decrypted emergency packet")

    print(f"[+] Recovered LCG: a=0x{a:016x}, c=0x{c:016x}")
    print(f"[+] Emergency telemetry: {plaintext.decode()}")
    print(f"[+] FLAG: {flag.group().decode()}")


if __name__ == "__main__":
    main()
