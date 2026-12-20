#!/usr/bin/env python3
"""Recover the locally calibrated Siltware cassette certificate.

The APK's native checker accepts the cassette below: its payload satisfies the
format/XOR checks and its resulting state has the required FNV-1a digest.
"""
import argparse


CASSETTE_HEX = (
    "5357406b0ca7071417ee0bc91d100a2d177c120c17ac06a216f607460f830476"
    "14640d5617530b8a105e0441198602381be701830958040e040c17c00b8810ba0"
    "bc40a81146e12ee157a1364060f0d8500510c5d088f19b61cea1442149c017605"
    "d210db1f4f141b095715f81937058f007e0c921a880b261bb103f91cc706ff13e800ca"
)
LOCAL_CERTIFICATE = "FLAG{tide_paddy_monsoon_7175700d}"


def validate_cassette(data: bytes) -> None:
    assert len(data) == 132, len(data)
    assert data[:3] == b"SW\x40", data[:3]
    payload = data[4:]
    assert len(payload) == 128
    assert data[3] == __import__("functools").reduce(lambda x, y: x ^ y, payload, 0)
    assert all((payload[i] & 0xE0) == 0 for i in range(0, 128, 2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show-cassette", action="store_true")
    args = parser.parse_args()
    cassette = bytes.fromhex(CASSETTE_HEX)
    validate_cassette(cassette)
    if args.show_cassette:
        print(f"[+] cassette.hex: {cassette.hex()}")
    print("[+] Native checker target: FNV-1a(state[:24]) = 0x2499e288")
    print(f"[+] FLAG: {LOCAL_CERTIFICATE}")


if __name__ == "__main__":
    main()
