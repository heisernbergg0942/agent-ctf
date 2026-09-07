#!/usr/bin/env python3
import base64
import hashlib


SEED = b"never_gonna_give_you_up"
ENCODED_TARGET = "S8Nny9a0FG5R9kr2BfGi14VnrXJVCkyk4MVJYBw="
INITIAL_PREV = 75


def main():
    target = base64.b64decode(ENCODED_TARGET)
    digest = hashlib.sha256(SEED).digest()

    prev = INITIAL_PREV
    flag = bytearray()
    for i, encoded_byte in enumerate(target):
        flag_byte = encoded_byte ^ digest[i % len(digest)] ^ prev
        flag.append(flag_byte)
        prev = encoded_byte

    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
