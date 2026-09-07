#!/usr/bin/env python3
import base64


FRAGMENTS = {
    0: "3RDBUEVUsTo=",
    1: "3xCSVS8P3m4=",
    2: "gnvPDEMPiWo=",
    3: "px/3IwtWhmg=",
    4: "tXjLUy8N2mw=",
    5: "tXqQUy8Y3iw=",
    6: "tSGQGEc+2Wg=",
    7: "tSPWAxtAkw==",
    8: "h3z8B0BRig==",
}

XOR_KEY = bytes.fromhex("ea4fa3607061ee59")
PERMUTATION = [3, 1, 4, 0, 2, 5, 6, 8, 7]


def decode_fragment(blob):
    raw = base64.b64decode(blob)
    return "".join(chr(byte ^ XOR_KEY[index % len(XOR_KEY)]) for index, byte in enumerate(raw))


def main():
    flag = "".join(decode_fragment(FRAGMENTS[slot]) for slot in PERMUTATION)
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
