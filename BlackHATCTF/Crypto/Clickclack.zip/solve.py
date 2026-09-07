#!/usr/bin/env python3
"""Recover the Click-Clack flag by attacking its singular elliptic curve."""

import argparse
import re
from hashlib import sha256
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from sympy.ntheory import discrete_log, sqrt_mod


P = 30147047372537667543227596509433268914148160199933678584277532878812522173123
A = 4295866710341558381730993001337260151326704354119856057045858346018488917551
B = 27915475329982779370228189153614202544988456477009880605661666567636553859719
G = (
    23660607485931404474159157392651047549672758508793488070957915230753900420346,
    8315837926899275371387974820365523190632259447349013169853248963499139967386,
)

Point = tuple[int, int]


def add(left: Point | None, right: Point | None) -> Point | None:
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if left == right:
        slope = (3 * x1 * x1 + A) * pow(2 * y1, -1, P) % P
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, P) % P
    x3 = (slope * slope - x1 - x2) % P
    return x3, (slope * (x1 - x3) - y1) % P


def multiply(point: Point, scalar: int) -> Point | None:
    result = None
    while scalar:
        if scalar & 1:
            result = add(result, point)
        point = add(point, point)  # type: ignore[assignment]
        scalar >>= 1
    return result


def singular_map(point: Point, repeated_root: int, tangent: int) -> int:
    """Map a point on the nodal cubic to an element of F_p^*."""
    x, y = point
    t = y * pow(x - repeated_root, -1, P) % P
    return (t + tangent) * pow(t - tangent, -1, P) % P


def parse_transcript(path: Path) -> tuple[Point, Point, bytes]:
    text = path.read_text(encoding="ascii")
    points = re.findall(r"Point\(x=(\d+), y=(\d+)\)", text)
    ciphertexts = re.findall(r"server->client : ([0-9a-fA-F]+)$", text, re.MULTILINE)
    if len(points) != 2 or len(ciphertexts) != 1:
        raise ValueError(f"could not parse handshake transcript: {path}")
    client, server = (tuple(map(int, point)) for point in points)
    return client, server, bytes.fromhex(ciphertexts[0])


def recover_flag(transcript: Path) -> bytes:
    client_public, server_public, encrypted = parse_transcript(transcript)

    # The discriminant is zero.  Write the cubic as
    # (x-r)^2(x+2r), then map its nonsingular points into F_p^*.
    repeated_root = (-3 * B * pow(2 * A, -1, P)) % P
    if (repeated_root**3 + A * repeated_root + B) % P != 0:
        raise ValueError("curve is not in the expected singular form")
    tangent = int(sqrt_mod(3 * repeated_root, P))

    mapped_generator = singular_map(G, repeated_root, tangent)
    mapped_server = singular_map(server_public, repeated_root, tangent)
    server_secret = int(discrete_log(P, mapped_server, mapped_generator))

    shared = multiply(client_public, server_secret)
    if shared is None:
        raise ValueError("invalid point at infinity as shared secret")
    key = sha256(str(shared[0]).encode()).digest()[:16]
    plaintext = unpad(AES.new(key, AES.MODE_CBC, encrypted[:16]).decrypt(encrypted[16:]), 16)
    return plaintext


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "transcript",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("extracted") / "clickclack" / "output.txt",
        help="path to output.txt",
    )
    args = parser.parse_args()
    flag = recover_flag(args.transcript)
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
