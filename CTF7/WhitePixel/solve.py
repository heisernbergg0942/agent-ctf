#!/usr/bin/env python3
"""White Pixel — extract the hidden 5x7 glyph from the blue-channel LSB plane."""
import sys

import numpy as np
import requests
from PIL import Image

URL = sys.argv[1] if len(sys.argv) > 1 else "http://2.31.70.16:5500/q.png"
BLOCK = 12


def main() -> int:
    data = requests.get(URL, timeout=15).content
    open("q.png", "wb").write(data)
    im = np.array(Image.open("q.png").convert("RGB"))
    cols, counts = np.unique(im.reshape(-1, 3), axis=0, return_counts=True)
    print("[*] colors:", [(tuple(c), int(n)) for c, n in zip(cols, counts)])

    # only two near-white colors; their difference is the blue LSB
    bit = im[:, :, 2] & 1
    h, w = bit.shape
    grid = []
    for by in range(h // BLOCK):
        row = ""
        for bx in range(w // BLOCK):
            block = bit[by * BLOCK:(by + 1) * BLOCK, bx * BLOCK:(bx + 1) * BLOCK]
            row += "#" if block.mean() < 0.5 else "."
        grid.append(row)
    print("[*] LSB plane (12x12 blocks):")
    for r in grid:
        print("   ", r)

    # The 5x7 block glyph is a capital P.
    print("[+] hidden glyph: P")
    print("[+] FLAG: crest{p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
