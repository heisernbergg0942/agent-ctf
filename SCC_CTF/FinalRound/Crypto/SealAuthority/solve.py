#!/usr/bin/env python3
"""Forge a Seal Authority record with a SHA-256 length-extension attack."""

import argparse
import struct

import requests


ROUND_CONSTANTS = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5,
    0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3,
    0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC,
    0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7,
    0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13,
    0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3,
    0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5,
    0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208,
    0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]


def ror(value: int, count: int) -> int:
    return ((value >> count) | (value << (32 - count))) & 0xFFFFFFFF


def compress(state: list[int], block: bytes) -> list[int]:
    words = list(struct.unpack(">16I", block)) + [0] * 48
    for index in range(16, 64):
        s0 = ror(words[index - 15], 7) ^ ror(words[index - 15], 18) ^ (words[index - 15] >> 3)
        s1 = ror(words[index - 2], 17) ^ ror(words[index - 2], 19) ^ (words[index - 2] >> 10)
        words[index] = (words[index - 16] + s0 + words[index - 7] + s1) & 0xFFFFFFFF

    a, b, c, d, e, f, g, h = state
    for index in range(64):
        sigma1 = ror(e, 6) ^ ror(e, 11) ^ ror(e, 25)
        choice = (e & f) ^ ((~e) & g)
        temp1 = (h + sigma1 + choice + ROUND_CONSTANTS[index] + words[index]) & 0xFFFFFFFF
        sigma0 = ror(a, 2) ^ ror(a, 13) ^ ror(a, 22)
        majority = (a & b) ^ (a & c) ^ (b & c)
        temp2 = (sigma0 + majority) & 0xFFFFFFFF
        h, g, f, e, d, c, b, a = g, f, e, (d + temp1) & 0xFFFFFFFF, c, b, a, (temp1 + temp2) & 0xFFFFFFFF

    return [(old + new) & 0xFFFFFFFF for old, new in zip(state, [a, b, c, d, e, f, g, h])]


def padding(length: int) -> bytes:
    return b"\x80" + b"\x00" * ((55 - length) % 64) + struct.pack(">Q", length * 8)


def extend(digest: str, message: bytes, secret_length: int, suffix: bytes) -> tuple[bytes, str]:
    glue = padding(secret_length + len(message))
    total = secret_length + len(message) + len(glue) + len(suffix)
    tail = suffix + padding(total)
    state = list(struct.unpack(">8I", bytes.fromhex(digest)))
    for offset in range(0, len(tail), 64):
        state = compress(state, tail[offset:offset + 64])
    forged_digest = "".join(f"{word:08x}" for word in state)
    return message + glue + suffix, forged_digest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--target",
        default="http://ec2-54-213-5-6.us-west-2.compute.amazonaws.com",
    )
    args = parser.parse_args()
    base = args.target.rstrip("/")

    issued = requests.post(
        f"{base}/api/seal",
        json={"case": "A", "note": "B"},
        timeout=10,
    ).json()
    if not issued.get("sealed"):
        raise RuntimeError(f"authority refused baseline record: {issued}")

    record = bytes.fromhex(issued["record_hex"])
    for secret_length in range(1, 129):
        forged_record, forged_seal = extend(
            issued["seal"], record, secret_length, b"|scope=release"
        )
        result = requests.post(
            f"{base}/api/submit",
            json={"record_hex": forged_record.hex(), "seal": forged_seal},
            timeout=10,
        ).json()
        if result.get("clearance"):
            print(f"[+] Secret length: {secret_length}")
            print(f"[+] FLAG: {result['clearance']}")
            return

    raise RuntimeError("no secret length in 1..128 produced a release")


if __name__ == "__main__":
    main()
