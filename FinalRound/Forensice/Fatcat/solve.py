#!/usr/bin/env python3
"""Decode the ASCII RGB values painted over the Fatcat image."""

import argparse
from pathlib import Path

from PIL import Image


# One point safely inside each painted circle, in reading order.
CIRCLE_CENTERS = [
    (80, 210), (195, 215), (320, 220), (450, 225), (570, 225),
    (70, 350), (190, 355), (320, 355), (445, 365), (560, 370),
    (70, 500), (195, 505), (340, 505), (455, 505), (585, 510),
    (75, 665),
]


def decode(image_path: Path) -> str:
    image = Image.open(image_path).convert("RGB")
    chunks = []

    for center in CIRCLE_CENTERS:
        rgb = image.getpixel(center)
        chunks.append("".join(chr(value) for value in rgb))

    return "".join(chunks)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Decode the Fatcat flag from painted RGB circles."
    )
    parser.add_argument("image", nargs="?", default="ah_plam.png")
    args = parser.parse_args()

    flag = decode(Path(args.image))
    if not (flag.startswith("MPTC{") and flag.endswith("}")):
        raise SystemExit(f"[-] Unexpected decoded value: {flag!r}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
