#!/usr/bin/env python3
"""Recover the authenticated AP/3 proof from the original Afterimage PNG."""

import binascii
import hashlib
import hmac
import struct
import sys
import zlib

import numpy as np
from PIL import Image


def idat_filters(path: str) -> bytes:
    data = open(path, "rb").read()
    pos, pieces = 8, []
    while pos < len(data):
        size = int.from_bytes(data[pos : pos + 4], "big")
        kind = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + size]
        pos += size + 12
        if kind == b"IDAT":
            pieces.append(chunk)
    raw = zlib.decompress(b"".join(pieces))
    return bytes(raw[i] for i in range(0, len(raw), 1 + 1024 * 3))


def stage1(path: str) -> tuple[bytes, bytes]:
    # Filter codes 1..4 are base-4 digits.  The first 6 decoded bytes are an
    # AP/3 marker and length; the zlib stream carries the stage instructions.
    filters = idat_filters(path)
    packed = bytes(
        sum((value - 1) << (2 * (3 - j)) for j, value in enumerate(filters[i : i + 4]))
        for i in range(0, len(filters), 4)
    )
    return packed, zlib.decompress(packed[6:])


def morton10(x: int, y: int) -> int:
    return sum((((x >> i) & 1) << (2 * i)) | (((y >> i) & 1) << (2 * i + 1)) for i in range(10))


def stage2(image: np.ndarray) -> bytes:
    h, w, _ = image.shape
    bits = []
    for y in range(h):
        for x in range(w):
            r, g, b = map(int, image[y, x])
            select = ((((r >> 2) * 3) ^ ((g >> 2) * 5) ^ ((b >> 2) * 7) ^ (x * 11) ^ (y * 13)) & 7) < 3
            if select:
                bits.append((morton10(x, y), (r & 1) ^ (b & 1)))
    bits.sort()
    values = [bit for _, bit in bits]
    return bytes(sum(values[i + j] << (7 - j) for j in range(8)) for i in range(0, len(values) - 7, 8))


def pcg(initstate: int, initseq: int):
    state, inc = 0, ((initseq << 1) | 1) & ((1 << 64) - 1)

    def next_u32() -> int:
        nonlocal state
        old = state
        state = (old * 6364136223846793005 + inc) & ((1 << 64) - 1)
        xorshifted, rot = (((old >> 18) ^ old) >> 27) & 0xFFFFFFFF, old >> 59
        return ((xorshifted >> rot) | (xorshifted << ((-rot) & 31))) & 0xFFFFFFFF

    next_u32()
    state = (state + initstate) & ((1 << 64) - 1)
    next_u32()
    return next_u32


def stage3(image: np.ndarray, digest: bytes) -> bytes:
    h, w, _ = image.shape
    pool = []
    for y in range(h):
        for x in range(w):
            r, g, b = map(int, image[y, x])
            if ((((r >> 2) * 11) + ((g >> 2) * 17) + ((b >> 2) * 23) + x * 5 + y * 7) & 15) in (2, 5, 9):
                pool.append((g >> 1) & 1)

    case = b"NSR-0217"
    a = bytes.fromhex("7a1c39e24fd865b0")
    b = bytes.fromhex("e9136cb2a04f7d58")
    nonce = bytes.fromhex("051160a96d7b299f")
    seed = hashlib.blake2s(b"AP3/PCG\0" + digest + case + a + b + nonce).digest()
    next_u32 = pcg(int.from_bytes(seed[:8], "little"), int.from_bytes(seed[8:16], "little"))
    order = list(range(len(pool)))
    for i in range(len(order) - 1, 0, -1):
        j = next_u32() % (i + 1)
        order[i], order[j] = order[j], order[i]
    values = [pool[i] for i in order]
    return bytes(sum(values[i + j] << (7 - j) for j in range(8)) for i in range(0, 109 * 8, 8))


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 else "afterimage.original.png"
    _, instructions = stage1(path)
    assert instructions.startswith(b"AP/3\n")
    image = np.asarray(Image.open(path))
    normal = image.copy()
    normal[:, :, 0] &= 0xFE
    normal[:, :, 1] &= 0xFD
    normal[:, :, 2] &= 0xFE
    digest = hashlib.sha256(normal.tobytes()).digest()
    stage2_wire = stage2(image)
    if not stage2_wire.startswith(b"AP2!"):
        raise RuntimeError("AP/3 stage-two extraction failed")
    frame = stage3(image, digest)
    assert frame[:4] == b"AP3F"
    header, length = frame[:10], int.from_bytes(frame[6:10], "big")
    ciphertext, tag = frame[10 : 10 + length], frame[10 + length :]
    case, a, b, nonce = b"NSR-0217", bytes.fromhex("7a1c39e24fd865b0"), bytes.fromhex("e9136cb2a04f7d58"), bytes.fromhex("051160a96d7b299f")
    material = digest + case + a + b + nonce
    enc_key = hashlib.blake2s(b"AP3/ENC\0" + material).digest()
    tag_key = hashlib.blake2s(b"AP3/TAG\0" + material).digest()
    expected = hashlib.blake2s(b"AP3/AUTH\0" + header + ciphertext, key=tag_key, digest_size=16).digest()
    if not hmac.compare_digest(expected, tag):
        raise RuntimeError("AP3 authentication failed")
    stream = b"".join(hashlib.blake2s(b"AP3/KS\0" + nonce + struct.pack(">I", i), key=enc_key).digest() for i in range((length + 31) // 32))
    text = zlib.decompress(bytes(x ^ y for x, y in zip(ciphertext, stream))).decode()
    flag = next(line.split("=", 1)[1] for line in text.splitlines() if line.startswith("proof="))
    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
