#!/usr/bin/env python3
"""
Focused analysis for Apsara PhotoBomb.

The encrypted frames are raw RGB buffers.  Several frame pairs reuse the same
CTR keystream, so XORing those ciphertexts cancels the stream and leaves a
plaintext XOR.  The clearest pair is roll_01 ^ roll_03; its black footer has a
structured low-bit payload.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re

import numpy as np
from PIL import Image


SHOTS = {
    1: ("roll_01.enc", 640, 480),
    2: ("roll_02.enc", 384, 800),
    3: ("roll_03.enc", 480, 640),
    4: ("roll_04.enc", 800, 384),
    5: ("roll_05.enc", 600, 512),
    6: ("roll_06.enc", 320, 960),
    7: ("roll_07.enc", 400, 768),
    8: ("roll_08.enc", 960, 320),
}

STRUCTURED_PAIRS = [(1, 3), (2, 6), (5, 7)]
FLAG_PATTERNS = [b"MPTC{", b"CNCC{", b"flag{", b"FLAG{", b"CTF{"]
FONT = {
    ".###.\n#...#\n#..##\n#.#.#\n##..#\n#...#\n.###.": "0",
    "####.\n....#\n....#\n.###.\n....#\n....#\n####.": "3",
    "...#.\n..##.\n.#.#.\n#..#.\n#####\n...#.\n...#.": "4",
    "#####\n#....\n####.\n....#\n....#\n#...#\n.###.": "5",
    "#...#\n##.##\n#.#.#\n#.#.#\n#...#\n#...#\n#...#": "M",
    "####.\n#...#\n#...#\n####.\n#....\n#....\n#....": "P",
    "#####\n..#..\n..#..\n..#..\n..#..\n..#..\n..#..": "T",
    ".###.\n#...#\n#....\n#....\n#....\n#...#\n.###.": "C",
    "#....\n#....\n####.\n#...#\n#...#\n#...#\n####.": "b",
    ".....\n.....\n.###.\n#...#\n#....\n#...#\n.###.": "c",
    "....#\n....#\n.####\n#...#\n#...#\n#...#\n.####": "d",
    ".....\n.....\n.###.\n#...#\n#####\n#....\n.###.": "e",
    "#....\n#....\n####.\n#...#\n#...#\n#...#\n#...#": "h",
    ".....\n.....\n####.\n#...#\n#...#\n#...#\n#...#": "n",
    ".....\n.....\n.###.\n#...#\n#...#\n#...#\n.###.": "o",
    ".....\n####.\n#...#\n#...#\n####.\n#....\n#....": "p",
    ".....\n.....\n#.##.\n##..#\n#....\n#....\n#....": "r",
    ".....\n.....\n.###.\n#....\n.###.\n....#\n####.": "s",
    ".#...\n.#...\n####.\n.#...\n.#...\n.#..#\n..##.": "t",
    ".....\n.....\n#...#\n#...#\n#...#\n#...#\n.####": "u",
    ".....\n.....\n#...#\n.#.#.\n..#..\n.#.#.\n#...#": "x",
    ".....\n.....\n.....\n.....\n.....\n.....\n#####": "_",
    "..##.\n.#...\n.#...\n#....\n.#...\n.#...\n..##.": "{",
    ".##..\n...#.\n...#.\n....#\n...#.\n...#.\n.##..": "}",
}


def load_ciphertext(dist_dir: Path, index: int) -> bytes:
    name, _, _ = SHOTS[index]
    return (dist_dir / name).read_bytes()


def xor_pair(dist_dir: Path, left: int, right: int) -> tuple[np.ndarray, bytes]:
    _, width, height = SHOTS[left]
    left_ct = load_ciphertext(dist_dir, left)
    right_ct = load_ciphertext(dist_dir, right)
    xored = bytes(a ^ b for a, b in zip(left_ct, right_ct))
    return np.frombuffer(xored, dtype=np.uint8).reshape(height, width, 3), xored


def bits_to_bytes(bits: np.ndarray, msb_first: bool) -> bytes:
    out = bytearray()
    usable = len(bits) - (len(bits) % 8)
    for pos in range(0, usable, 8):
        chunk = bits[pos : pos + 8]
        value = 0
        if msb_first:
            for bit in chunk:
                value = (value << 1) | int(bit)
        else:
            for shift, bit in enumerate(chunk):
                value |= int(bit) << shift
        out.append(value)
    return bytes(out)


def scan_bits(label: str, bits: np.ndarray) -> list[bytes]:
    hits: list[bytes] = []
    for invert in (False, True):
        candidate_bits = bits ^ int(invert)
        for offset in range(8):
            sliced = candidate_bits[offset:]
            for msb_first in (True, False):
                data = bits_to_bytes(sliced, msb_first)
                for pattern in FLAG_PATTERNS:
                    found = data.find(pattern)
                    if found != -1:
                        hit = data[found : found + 120]
                        print(
                            f"[+] {label}: invert={invert} offset={offset} "
                            f"msb_first={msb_first}: {hit!r}"
                        )
                        hits.append(hit)
                for match in re.finditer(rb"[ -~]{20,}", data):
                    text = match.group(0)
                    if any(token in text for token in (b"MPT", b"PTC", b"CTF", b"flag")):
                        print(f"[*] printable candidate in {label}: {text!r}")
    return hits


def save_bitplane(bitplane: np.ndarray, output_path: Path, scale_x: int, scale_y: int) -> None:
    image = Image.fromarray((bitplane * 255).astype(np.uint8), "L")
    image = image.resize(
        (bitplane.shape[1] * scale_x, bitplane.shape[0] * scale_y),
        Image.Resampling.NEAREST,
    )
    image.save(output_path)


def glyph_key(cell: np.ndarray) -> str:
    # The embedded font is 5x7, scaled 2x in both axes.
    glyph = cell.reshape(7, 2, 5, 2).max(axis=(1, 3))
    return "\n".join("".join("#" if value else "." for value in row) for row in glyph)


def decode_cells(bitplane: np.ndarray, x_start: int, y_start: int, count: int) -> str:
    chars = []
    for index in range(count):
        x = x_start + index * 12
        cell = bitplane[y_start : y_start + 14, x : x + 10]
        key = glyph_key(cell)
        try:
            chars.append(FONT[key])
        except KeyError as exc:
            raise ValueError(f"unknown glyph at index {index}, x={x}, y={y_start}:\n{key}") from exc
    return "".join(chars)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, default=Path(__file__).with_name("dist"))
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("analysis_out"))
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)

    all_hits: list[bytes] = []
    for left, right in STRUCTURED_PAIRS:
        arr, raw = xor_pair(args.dist, left, right)
        _, width, height = SHOTS[left]
        pair_name = f"xor_{left:02d}_{right:02d}_{width}x{height}"

        Image.fromarray(arr, "RGB").save(args.out / f"{pair_name}.png")
        print(f"[*] wrote {args.out / f'{pair_name}.png'}")

        for pattern in FLAG_PATTERNS:
            found = raw.find(pattern)
            if found != -1:
                hit = raw[found : found + 120]
                print(f"[+] raw hit in {pair_name}: {hit!r}")
                all_hits.append(hit)

        # The cleanest visible evidence is in roll_01 ^ roll_03, rows 453..464.
        if (left, right) == (1, 3):
            strip = (arr[453:465, :, 0] & 1).astype(np.uint8)
            save_bitplane(strip, args.out / "xor_01_03_footer_lsb_rows_453_464.png", 16, 48)
            all_hits.extend(scan_bits("xor_01_03 footer row-major", strip.flatten()))
            all_hits.extend(scan_bits("xor_01_03 footer column-major", strip.T.flatten()))

            print("[*] row densities for the suspicious footer:")
            for row_index, count in enumerate(strip.sum(axis=1), start=453):
                print(f"    y={row_index}: {int(count)} set bits")

    # The flag is split across the readable footer LSBs of two structured
    # pairwise XORs.  View the XOR bytes in the second image's dimensions.
    arr_13, _ = xor_pair(args.dist, 1, 3)
    right_13 = arr_13.reshape(640, 480, 3)
    bit_13 = (right_13[:, :, 0] & 1).astype(np.uint8)
    chunk_1 = decode_cells(bit_13, x_start=91, y_start=605, count=25)

    arr_57, _ = xor_pair(args.dist, 5, 7)
    right_57 = arr_57.reshape(768, 400, 3)
    bit_57 = (right_57[:, :, 0] & 1).astype(np.uint8)
    chunk_2 = decode_cells(bit_57, x_start=39, y_start=733, count=27)

    flag = chunk_1 + chunk_2
    print(f"[+] decoded chunk 1: {chunk_1}")
    print(f"[+] decoded chunk 2: {chunk_2}")
    print(f"[+] FLAG: {flag}")
    return 0

    if all_hits:
        print(f"[+] FLAG: {all_hits[0].decode(errors='replace')}")
        return 0

    print("[!] No direct flag marker recovered yet.")
    print("[!] Inspect analysis_out/xor_01_03_footer_lsb_rows_453_464.png next.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
