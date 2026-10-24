#!/usr/bin/env python3
"""Solve SEVENFOLD / INTEGRAL SIX (6-round AES integral attack)."""
import argparse
import json
import socket
import subprocess
import zipfile
from pathlib import Path

HOST, PORT = "59.153.245.196", 1338
HERE = Path(__file__).resolve().parent
CACHE = HERE / "bitmaps"
aes_namespace = {}
with zipfile.ZipFile(HERE / "give_to_player.zip") as archive:
    exec(archive.read("give_to_player/aes.py"), aes_namespace)
SBOX, AES6, crypt = aes_namespace["SBOX"], aes_namespace["AES6"], aes_namespace["crypt"]
INV = bytes(SBOX.index(i) for i in range(256))
RCON = (0, 1, 2, 4, 8, 16, 32, 64, 128, 27, 54)
MAP_SIZE = 16 + 8 * ((1 << 26) + 1)
POSITIONS = ((0, 13, 10, 7), (4, 1, 14, 11), (8, 5, 2, 15), (12, 9, 6, 3))


def recv_until(sock, needle):
    data = bytearray()
    while needle not in data:
        part = sock.recv(65536)
        if not part:
            raise ConnectionError("server closed connection")
        data += part
    return bytes(data)


def fetch(group, structure, target):
    """Download exactly one bitmap, retaining it for interrupted reruns."""
    with socket.create_connection((HOST, PORT), timeout=30) as sock:
        banner = recv_until(sock, b"> ")
        public_line = next(x for x in banner.splitlines() if x.startswith(b"PUBLIC="))
        public = json.loads(public_line[7:])
        sock.sendall(b"2\n")
        recv_until(sock, b"group (0-3)> ")
        sock.sendall(f"{group}\n".encode())
        recv_until(sock, b"structure (0-5)> ")
        sock.sendall(f"{structure}\n".encode())
        header = recv_until(sock, b"\n")
        if not header.startswith(b"BYTES="):
            raise RuntimeError(header.decode(errors="replace"))
        size = int(header.split(b"=", 1)[1])
        if size != MAP_SIZE:
            raise RuntimeError(f"unexpected bitmap size: {size}")
        tmp = target.with_suffix(".part")
        with tmp.open("wb") as out:
            remain = size
            while remain:
                chunk = sock.recv(min(1 << 20, remain))
                if not chunk:
                    raise ConnectionError(f"truncated bitmap ({remain} bytes missing)")
                out.write(chunk)
                remain -= len(chunk)
        tmp.replace(target)
    return public


def parity_tables(filename):
    """Return parity of ciphertext-byte multiplicities for each bitmap axis.

    The bitmap stores a bit for each 32-bit diagonal ciphertext value, toggled
    once per occurrence.  Reducing along the other three axes produces the
    parity needed for the XOR integral test without expanding 2**32 blocks.
    """
    helper = HERE / "reduce_bitmap"
    if not helper.is_file():
        subprocess.run(["gcc", "-O3", "-o", str(helper), str(HERE / "reduce_bitmap.c")], check=True)
    raw = subprocess.check_output([str(helper), str(filename)])
    if len(raw) != 800:
        raise RuntimeError("bitmap reduction failed")
    table0 = []
    for block in range(4):
        word = int.from_bytes(raw[8 * block:8 * block + 8], "little")
        table0.extend((word >> bit) & 1 for bit in range(64))
    return [table0] + [list(raw[32 + 256 * axis:32 + 256 * (axis + 1)]) for axis in range(3)]


def candidates(table):
    return [key for key in range(256)
            if __import__("functools").reduce(lambda a, c: a ^ INV[c ^ key],
                                                (c for c in range(256) if table[c]), 0) == 0]


def invert_schedule(last_key):
    words = [list(last_key[i:i + 4]) for i in range(0, 16, 4)]
    for round_no in range(6, 0, -1):
        prev = [None] * 4
        prev[3] = [a ^ b for a, b in zip(words[3], words[2])]
        prev[2] = [a ^ b for a, b in zip(words[2], words[1])]
        prev[1] = [a ^ b for a, b in zip(words[1], words[0])]
        temp = [SBOX[x] for x in prev[3][1:] + prev[3][:1]]
        temp[0] ^= RCON[round_no]
        prev[0] = [a ^ b for a, b in zip(words[0], temp)]
        words = prev
    return bytes(x for word in words for x in word)


def main():
    global HOST, PORT
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=HOST)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--maps", type=int, default=6, help="structures per diagonal")
    args = parser.parse_args()
    HOST, PORT = args.host, args.port
    CACHE.mkdir(exist_ok=True)

    public = None
    possible = [[set(range(256)) for _ in range(4)] for _ in range(4)]
    for group in range(4):
        for structure in range(args.maps):
            fn = CACHE / f"g{group}_s{structure}.bt"
            if not fn.is_file() or fn.stat().st_size != MAP_SIZE:
                print(f"[*] downloading group {group}, structure {structure}", flush=True)
                public = fetch(group, structure, fn)
            else:
                print(f"[*] reusing {fn.name}", flush=True)
            tables = parity_tables(fn)
            for axis, table in enumerate(tables):
                possible[group][axis] &= set(candidates(table))
                print(f"    group {group} axis {axis}: {sorted(possible[group][axis])}", flush=True)

    if public is None:
        # A cheap fresh connection obtains public data when every map is cached.
        with socket.create_connection((HOST, PORT), timeout=30) as sock:
            banner = recv_until(sock, b"> ")
            public = json.loads(next(x for x in banner.splitlines() if x.startswith(b"PUBLIC="))[7:])
    last = bytearray(16)
    for group, locations in enumerate(POSITIONS):
        for axis, loc in enumerate(locations):
            opts = possible[group][axis]
            if len(opts) != 1:
                raise RuntimeError(f"ambiguous key byte at {loc}: {sorted(opts)}")
            last[loc] = opts.pop()
    key = invert_schedule(last)
    if AES6(key).encrypt_block(bytes(16)).hex() != public["ct"]:
        raise RuntimeError("recovered key failed the public AES test")
    flag = crypt(bytes.fromhex(public["flag_ct"]), key, bytes.fromhex(public["nonce"])).decode()
    print("[+] FLAG: " + flag)


if __name__ == "__main__":
    main()
