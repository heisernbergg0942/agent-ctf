#!/usr/bin/env python3
"""Exploit the CS-330 RSA-CRT fault and forge the blocklisted docket seal."""

import argparse
import hashlib
import math
import re
import socket


PROMPT = b"CS330> "
E = 65537
TEST_TEXT = b"probe"
FLAG_RE = re.compile(rb"flag\{[^}\r\n]+\}")


class SealBox:
    def __init__(self, host, port, timeout):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.read_until(PROMPT)

    def close(self):
        self.sock.close()

    def read_until(self, marker):
        data = bytearray()
        while marker not in data:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("service closed the connection")
            data.extend(chunk)
        return bytes(data)

    def command(self, line):
        self.sock.sendall(line.encode("ascii") + b"\n")
        return self.read_until(PROMPT)


def encoded_digest(digest, size):
    padding_length = size - len(digest) - 3
    if padding_length < 8:
        raise ValueError("RSA modulus is too small for the documented signing block")
    return int.from_bytes(b"\x00\x01" + b"\xff" * padding_length + b"\x00" + digest, "big")


def extract_public_key(response):
    match = re.search(
        rb"MODULUS N \(\d+ BIT\)\s+((?:[0-9a-f]{64}\s+)+).*?EXPONENT E\s+(\d+)",
        response,
        re.DOTALL,
    )
    if not match:
        raise RuntimeError("could not parse public key")
    modulus = int(b"".join(re.findall(rb"[0-9a-f]{64}", match.group(1))), 16)
    exponent = int(match.group(2))
    return modulus, exponent


def extract_signature(response, size):
    chunks = re.findall(rb"^\s+([0-9a-f]{64})\s*$", response, re.MULTILINE)
    signature_hex = b"".join(chunks)
    if len(signature_hex) != size * 2:
        raise RuntimeError("could not parse self-test signature")
    return int(signature_hex, 16)


def enter_maintenance(box):
    if b"MAINTENANCE" in box.command("MODE"):
        return
    status = box.command("STATUS")
    serial = re.search(rb"SERIAL\s+CS-330/(\d+)", status)
    if not serial:
        raise RuntimeError("could not parse equipment serial")
    access_code = serial.group(1)[:4][::-1].decode("ascii")
    response = box.command("MAINT " + access_code)
    if b"MAINTENANCE" not in response and b"ACCEPTED" not in response:
        raise RuntimeError("maintenance access was rejected")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host", nargs="?", default="ec2-35-91-184-244.us-west-2.compute.amazonaws.com")
    parser.add_argument("port", nargs="?", type=int, default=1987)
    parser.add_argument("--attempts", type=int, default=128)
    parser.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args()

    box = SealBox(args.host, args.port, args.timeout)
    try:
        n, exponent = extract_public_key(box.command("PUB"))
        if exponent != E:
            raise RuntimeError(f"unexpected public exponent {exponent}")
        size = (n.bit_length() + 7) // 8

        docket = box.command("DOCKET")
        digest_match = re.search(rb"SHA-256\s+([0-9a-f]{64})", docket)
        if not digest_match:
            raise RuntimeError("could not parse docket digest")
        target_digest = bytes.fromhex(digest_match.group(1).decode("ascii"))

        enter_maintenance(box)
        test_block = encoded_digest(hashlib.sha256(TEST_TEXT).digest(), size)
        factor = None
        for attempt in range(1, args.attempts + 1):
            response = box.command("SELFTEST " + TEST_TEXT.decode("ascii"))
            signature = extract_signature(response, size)
            candidate = math.gcd(pow(signature, exponent, n) - test_block, n)
            print(f"[*] self-test {attempt}: " + ("fault" if 1 < candidate < n else "valid"))
            if 1 < candidate < n:
                factor = candidate
                break
        if factor is None:
            raise RuntimeError("no CRT fault observed before the attempt limit")

        other = n // factor
        private_exponent = pow(exponent, -1, (factor - 1) * (other - 1))
        target_block = encoded_digest(target_digest, size)
        forged = pow(target_block, private_exponent, n)
        if pow(forged, exponent, n) != target_block:
            raise RuntimeError("offline signature verification failed")
        print(f"[+] factored N into {factor.bit_length()}- and {other.bit_length()}-bit primes")
        print("[+] forged seal verifies offline")

        response = box.command("PRESENT " + forged.to_bytes(size, "big").hex())
        flag = FLAG_RE.search(response)
        if not flag:
            raise RuntimeError("seal was presented but no flag was returned")
        print("[+] FLAG:", flag.group().decode("ascii"))
    finally:
        box.close()


if __name__ == "__main__":
    main()
