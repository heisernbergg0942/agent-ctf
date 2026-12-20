#!/usr/bin/env python3
"""Local end-to-end validation of the herding attack (no server)."""
import hashlib
import os
import struct
import subprocess
import sys

DOMAIN = b"LMC/H1/river-hash/v1\x00"
REPORT_LEN = 208
WIDTH, DEPTH = 256, 8
SALT = bytes.fromhex("5368a3215ce1e4780eef505d96e7035f")
BITS = 40
OUTDIR = "herd_cache"
HERD = "./river_herd"


def compress(state: int, block: bytes, salt: bytes, bits: int) -> int:
    encoded = DOMAIN + salt + bytes([bits]) + state.to_bytes(8, "big") + block
    return int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big") >> (64 - bits)


def digest(message: bytes, salt: bytes, bits: int) -> int:
    state = 0
    zeros = (-(len(message) + 1 + 8)) % 16
    data = message + b"\x80" + bytes(zeros) + (8 * len(message)).to_bytes(8, "big")
    for off in range(0, len(data), 16):
        state = compress(state, data[off:off + 16], salt, bits)
    return state


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    subprocess.run([HERD, "build", SALT.hex(), str(BITS), OUTDIR], check=True)

    # load leaves / root / edges
    leaves = []
    with open(f"{OUTDIR}/leaves.bin", "rb") as f:
        for _ in range(WIDTH):
            leaves.append(struct.unpack("<Q", f.read(8))[0])
    with open(f"{OUTDIR}/root.bin", "rb") as f:
        root = struct.unpack("<Q", f.read(8))[0]

    edges = []
    raw = open(f"{OUTDIR}/edges.bin", "rb").read()
    off = 0
    for l in range(DEPTH):
        w = WIDTH >> l
        chunk = []
        for _ in range(w):
            parent, block = struct.unpack_from("<H16s", raw, off)
            off += 18
            chunk.append((parent, block))
        edges.append(chunk)
    print(f"edges parsed ok, root={root:010x}")

    # verify every leaf walks to root via Python reference compress
    bad = 0
    for i in range(WIDTH):
        s = leaves[i]
        c = i
        for l in range(DEPTH):
            parent, block = edges[l][c]
            s = compress(s, block, SALT, BITS)
            c = parent
        if s != root:
            bad += 1
    print(f"leaf->root walk: {'ALL OK' if bad == 0 else f'{bad} BAD'}")

    # commit value H
    PAD = b"\x80" + b"\x00" * 7 + (8 * REPORT_LEN).to_bytes(8, "big")
    H = compress(root, PAD, SALT, BITS)
    print(f"commit H = {H:010x}")

    # simulate server: random 64-byte bulletin
    import random
    bulletin = bytes(random.getrandbits(8) for _ in range(64))
    h4 = 0
    for off in range(0, 64, 16):
        h4 = compress(h4, bulletin[off:off + 16], SALT, BITS)
    print(f"h4 = {h4:010x}")

    # C search for connect block
    subprocess.run([HERD, "search", SALT.hex(), str(BITS), f"{h4:010x}", OUTDIR, "16"],
                   check=True)
    leaf_idx, ctr = open(f"{OUTDIR}/connect.txt").read().split()
    leaf_idx, ctr = int(leaf_idx), int(ctr, 16)
    m5 = ctr.to_bytes(8, "little") + b"\x00" * 8
    assert compress(h4, m5, SALT, BITS) == leaves[leaf_idx], "connect mismatch"

    # assemble report
    blocks = [m5]
    c = leaf_idx
    for l in range(DEPTH):
        parent, block = edges[l][c]
        blocks.append(block)
        c = parent
    report = bulletin + b"".join(blocks)
    assert len(report) == REPORT_LEN, f"len {len(report)}"
    d = digest(report, SALT, BITS)
    print(f"digest(report) = {d:010x}, target = {H:010x}")
    print("LOCAL ATTACK:", "SUCCESS" if d == H else "FAILURE")


if __name__ == "__main__":
    main()
