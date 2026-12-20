#!/usr/bin/env python3
"""Recover an ECDSA key by intersecting 256 candidates per signature."""

import argparse
import hashlib
import json
from pathlib import Path

N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)


def point_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    x, y = a
    xx, yy = b
    if x == xx and (y + yy) % P == 0:
        return None
    if a == b:
        slope = 3 * x * x * pow(2 * y, -1, P) % P
    else:
        slope = (yy - y) * pow(xx - x, -1, P) % P
    rx = (slope * slope - x - xx) % P
    return rx, (slope * (x - rx) - y) % P


def point_mul(k, point=G):
    result = None
    while k:
        if k & 1:
            result = point_add(result, point)
        point = point_add(point, point)
        k >>= 1
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "challenge",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent / "Chalenge Source" / "challenge.json",
        help="path to challenge.json (default: bundled Chalenge Source/challenge.json)",
    )
    args = parser.parse_args()

    data = json.loads(args.challenge.read_text())
    signatures = data["signatures"]
    candidate_sets = []
    nonce_maps = []

    # k = leak * 2^8 + low. For each low byte, ECDSA gives one d candidate.
    for sig in signatures:
        r, s, z, leak = sig["r"], sig["s"], sig["z"], sig["leak"]
        nonce_map = {}
        for low in range(256):
            k = (leak << 8) | low
            d = (s * k - z) * pow(r, -1, N) % N
            nonce_map[d] = k
        nonce_maps.append(nonce_map)
        candidate_sets.append(set(nonce_map))

    candidates = set.intersection(*candidate_sets)
    assert len(candidates) == 1, f"expected one key, got {len(candidates)}"
    d = candidates.pop()
    print(f"[+] Private key (decimal): {d}")
    print(f"[+] Private key (hex): {d:064x}")

    # Independent verification: public key, message hashes, nonce leak format,
    # nonce point x-coordinate, and ECDSA equation must all agree.
    public_key = (data["public_key"]["x"], data["public_key"]["y"])
    assert point_mul(d) == public_key
    for sig, nonce_map in zip(signatures, nonce_maps):
        k = nonce_map[d]
        assert k >> 8 == sig["leak"] and 0 <= (k & 0xFF) < 256
        assert int.from_bytes(hashlib.sha256(sig["message"].encode()).digest(), "big") == sig["z"]
        assert point_mul(k)[0] % N == sig["r"]
        assert (sig["s"] * k - sig["z"] - sig["r"] * d) % N == 0
    print("[+] Verified d*G == Q and all 8 nonces/signatures")

    # The successful decoding uses the raw 32-byte big-endian private scalar.
    digest = hashlib.sha256(d.to_bytes(32, "big")).digest()
    ciphertext = bytes.fromhex(data["encrypted_flag"])
    plaintext = bytes(c ^ digest[i % len(digest)] for i, c in enumerate(ciphertext))
    assert plaintext.startswith(b"NVR{") and plaintext.endswith(b"}")
    assert all(0x20 <= c < 0x7F for c in plaintext)
    print(f"[+] FLAG: {plaintext.decode()}")


if __name__ == "__main__":
    main()
