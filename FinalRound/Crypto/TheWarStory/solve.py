#!/usr/bin/env python3
"""Decrypt The War Story (ADFGVX; square key FIRE, transposition key SOMME)."""

import argparse
from pathlib import Path

LABELS = "ADFGVX"
SQUARE_KEY = "FIRE"
TRANSPOSITION_KEY = "SOMME"
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def keyed_alphabet(key: str) -> str:
    return "".join(dict.fromkeys(key + ALPHABET))


def undo_columnar_transposition(ciphertext: str, key: str) -> str:
    """Undo row-wise input, then columns read in stable alphabetical key order."""
    n, width = len(ciphertext), len(key)
    rows = (n + width - 1) // width
    remainder = n % width
    lengths = [rows if remainder == 0 or i < remainder else rows - 1
               for i in range(width)]
    order = sorted(range(width), key=lambda i: (key[i], i))

    columns = [""] * width
    offset = 0
    for i in order:
        columns[i] = ciphertext[offset:offset + lengths[i]]
        offset += lengths[i]
    assert offset == n

    return "".join(columns[col][row] for row in range(rows)
                   for col in range(width) if row < len(columns[col]))


def apply_columnar_transposition(plaintext: str, key: str) -> str:
    """Encryption direction, used only to prove the decryption round-trip."""
    rows = [plaintext[i:i + len(key)] for i in range(0, len(plaintext), len(key))]
    order = sorted(range(len(key)), key=lambda i: (key[i], i))
    return "".join(row[i] for i in order for row in rows if i < len(row))


def decrypt(ciphertext: str) -> str:
    square = dict(zip((r + c for r in LABELS for c in LABELS),
                      keyed_alphabet(SQUARE_KEY)))
    fractionated = undo_columnar_transposition(ciphertext, TRANSPOSITION_KEY)
    assert len(fractionated) % 2 == 0
    plaintext = "".join(square[fractionated[i:i + 2]]
                        for i in range(0, len(fractionated), 2))
    assert apply_columnar_transposition(fractionated, TRANSPOSITION_KEY) == ciphertext
    return plaintext


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "ciphertext",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent / "Challenge" / "Ciphertext.txt",
        help="path to Ciphertext.txt (default: bundled Challenge/Ciphertext.txt)",
    )
    args = parser.parse_args()

    ciphertext = args.ciphertext.read_text(encoding="ascii").strip()
    plaintext = decrypt(ciphertext)
    print(f"[+] Exact plaintext: {plaintext}")
    words = "THE_GERMAN_CRYPTOGRAPHY"
    print(f"[+] FLAG CANDIDATE (uppercase snake_case): NVR{{{words}}}")
    print("[!] Rejected by platform: NVR{THEGERMANCRYPTOGRAPHY}")
    print("[!] Rejected by platform: NVR{the_german_cryptography}")


if __name__ == "__main__":
    main()
