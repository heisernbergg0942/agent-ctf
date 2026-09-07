#!/usr/bin/env python3
"""Solve Ghost Command Level 2 by decrypting the pink_grave payload."""

import base64

__k = bytes([107, 104, 109, 97, 111, 99, 104, 95, 99, 117, 116, 101])  # "khmaoch_cute"
__s = bytes([112, 105, 110, 107, 95, 103, 114, 97, 118, 101])          # "pink_grave"

pink_b64 = 'ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs='
data = base64.b64decode(pink_b64)

out = bytearray()
for i, v in enumerate(data):
    out.append(v ^ __k[i % 12] ^ __s[i % 10] ^ ((i * 17 + 3) & 255))

flag = bytes(out)[::-1].decode()
print('[+] FLAG:', flag)
