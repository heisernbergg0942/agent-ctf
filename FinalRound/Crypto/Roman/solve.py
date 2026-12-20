#!/usr/bin/env python3
"""Decrypt the word-wise Caesar shifts used by Roman."""

import argparse
import re
from pathlib import Path

SHIFTS = (7, 9, 11, 17)


def shift(text, amount):
    result = []
    for char in text:
        if char.isalpha():
            base = ord("A") if char.isupper() else ord("a")
            result.append(chr((ord(char) - base + amount) % 26 + base))
        else:
            result.append(char)
    return "".join(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "ciphertext",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().with_name("ciphertext.txt"),
        help="path to the ciphertext (default: bundled ciphertext.txt)",
    )
    args = parser.parse_args()

    ciphertext = args.ciphertext.read_text().strip()
    match = re.fullmatch(r"(\w+)\{(\w+)_(\w+)_(\w+)\}", ciphertext)
    if not match:
        raise ValueError("Unexpected ciphertext format")
    words = match.groups()
    plaintext_words = [shift(word, -amount) for word, amount in zip(words, SHIFTS)]
    plaintext = f"{plaintext_words[0]}{{{'_'.join(plaintext_words[1:])}}}"

    # Prove that the inverse shifts reproduce every supplied ciphertext word.
    assert all(
        shift(word, amount) == encrypted
        for word, amount, encrypted in zip(plaintext_words, SHIFTS, words)
    )
    print(f"[+] Word shifts: {SHIFTS}")
    print(f"[+] FLAG: {plaintext}")


if __name__ == "__main__":
    main()
