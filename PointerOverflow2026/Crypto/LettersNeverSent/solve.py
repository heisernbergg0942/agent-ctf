#!/usr/bin/env python3
"""Decrypt Pointer Overflow CTF 2026: Letters Never Sent."""

import string

CIPHERTEXT = "XGPTP{2.1486.B6VXHETG6NWPCSPX.ACJFGYCM74OVNY2JMO7BIBSHPM}"
KEY = "MURMUR"


def beaufort_decrypt(ciphertext: str, key: str) -> str:
    """Decrypt a Beaufort ciphertext, advancing the key on A-Z only."""
    result: list[str] = []
    key_index = 0
    for char in ciphertext:
        if char in string.ascii_uppercase:
            cipher_value = ord(char) - ord("A")
            key_value = ord(key[key_index % len(key)]) - ord("A")
            result.append(chr(ord("A") + (key_value - cipher_value) % 26))
            key_index += 1
        else:
            result.append(char)
    return "".join(result)


if __name__ == "__main__":
    print(f"[+] FLAG: {beaufort_decrypt(CIPHERTEXT, KEY)}")
