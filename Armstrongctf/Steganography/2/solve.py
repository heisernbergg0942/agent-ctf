#!/usr/bin/env python3
"""Recover the PRNG-permuted, channel-steered LSB payload from the avatar."""

import argparse
import binascii
import io
import json
import random
import zipfile
import zlib
from pathlib import Path

from PIL import Image


def bits_to_int(bits: list[int]) -> int:
    value = 0
    for bit in bits:
        value = (value << 1) | bit
    return value


def recover(image_data: bytes) -> tuple[dict, int, int]:
    # PNG layout: signature (8), length (4), "IHDR" (4), then 13 data bytes.
    ihdr = image_data[16:29]
    seed = binascii.crc32(ihdr) & 0xFFFFFFFF
    image = Image.open(io.BytesIO(image_data)).convert("RGB")
    width, height = image.size

    coordinates = [(x, y) for y in range(height) for x in range(width)]
    random.Random(seed).shuffle(coordinates)
    pixels = image.load()
    bits = [pixels[x, y][(x + y) % 3] & 1 for x, y in coordinates]

    length = bits_to_int(bits[:32])
    if length <= 0 or 32 + length * 8 > len(bits):
        raise ValueError(f"invalid embedded payload length: {length}")
    payload = bytes(bits_to_int(bits[32 + offset * 8 : 40 + offset * 8]) for offset in range(length))
    return json.loads(zlib.decompress(payload)), seed, length


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "bundle",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("covert-pixel-dispatcher.zip"),
    )
    args = parser.parse_args()
    with zipfile.ZipFile(args.bundle) as archive:
        image_name = next(name for name in archive.namelist() if name.endswith("profile_avatar.png"))
        decoded, seed, length = recover(archive.read(image_name))

    print(f"[+] IHDR CRC32 seed: 0x{seed:08x}")
    print(f"[+] Permuted LSB payload length: {length} bytes")
    print(f"[+] FLAG: {decoded['operator_flag']}")


if __name__ == "__main__":
    main()
