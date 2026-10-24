#!/usr/bin/env python3
"""Solve POCTF 2026, The Apparatus: Rapport."""

PRIMARY = r"RWIYJ}=468:>4VN9<H77POVT9KU:[2Q=QN]OP]I^ZJVT:7a^8TE:WJOO&"
SECONDARY = r'D"&xen|&frf(h~$c{n1$d"&ylg(hwic|n%hti}s$d}z%rq|&wiv}xsif4&|i"wvjr"|nj$yi 3'
KEY = "CIGFE"


def decrypt_printable_vigenere(ciphertext: str, key: str) -> str:
    """Subtract A=0..Z=25 key shifts over the printable ASCII alphabet."""
    return "".join(
        chr(32 + (ord(char) - 32 - (ord(key[i % len(key)]) - ord("A"))) % 95)
        for i, char in enumerate(ciphertext)
    )


if __name__ == "__main__":
    print(f"[+] FLAG: {decrypt_printable_vigenere(PRIMARY, KEY)}")
    print(f"[+] Secondary: {decrypt_printable_vigenere(SECONDARY, KEY)}")
