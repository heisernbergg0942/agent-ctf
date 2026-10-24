#!/usr/bin/env python3
"""Recover the PWN02 flag from a TLS service."""

import argparse
import hashlib
import socket
import ssl
import struct

HELLO = bytes.fromhex("deadbeefcafebabe0102030405060708")


def recv_line(sock: socket.socket) -> bytes:
    result = bytearray()
    while not result.endswith(b"\n"):
        part = sock.recv(1)
        if not part:
            raise EOFError("server closed the connection")
        result += part
    return bytes(result)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    args = parser.parse_args()

    raw = socket.create_connection((args.host, args.port), timeout=20)
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    with context.wrap_socket(raw, server_hostname=args.host) as sock:
        sock.sendall(struct.pack("<I", 17) + b"\x01" + HELLO)
        greeting = recv_line(sock)
        print(greeting.decode(errors="replace"), end="")

        # The first line leaks the material for the low-world session key.
        leaked = bytes.fromhex(greeting.split()[-1])
        session_key = hashlib.sha256(leaked + b"svattt").digest()

        # The service emits two informational lines after the key.  Drain them
        # before transmitting the framed request so the next read is the flag.
        sock.settimeout(0.15)
        try:
            while True:
                print(recv_line(sock).decode(errors="replace"), end="")
        except (TimeoutError, socket.timeout):
            pass

        # Opcode 0x40 checks payload bytes 0x40..0x43 against 0xdeadbeef.
        plaintext = b"\x40" + b"A" * 64 + struct.pack("<I", 0xDEADBEEF)
        sequence = 0
        ciphertext = bytearray(plaintext)
        for offset in range(0, len(ciphertext), 32):
            stream = hashlib.sha256(
                session_key + struct.pack("<II", sequence, offset // 32)
            ).digest()
            for index in range(min(32, len(ciphertext) - offset)):
                ciphertext[offset + index] ^= stream[index]

        tag = hashlib.sha256(
            session_key + struct.pack("<I", sequence) + ciphertext
        ).digest()[:8]
        sock.sendall(
            struct.pack("<I", 12 + len(ciphertext))
            + struct.pack("<I", sequence)
            + ciphertext
            + tag
        )

        sock.settimeout(3)
        response = bytearray()
        try:
            while True:
                part = sock.recv(4096)
                if not part:
                    break
                response += part
        except socket.timeout:
            pass
        print(response.decode(errors="replace"), end="")


if __name__ == "__main__":
    main()
