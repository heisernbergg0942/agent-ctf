#!/usr/bin/env python3
"""
REV_DarkPort solver.

Protocol: custom binary framing over TCP.
  frame = "DK" | ver(1) | type(1) | len(2, BE) | payload | crc16(2, BE)
  crc16 = CRC-16/CCITT-FALSE over (ver .. payload), i.e. everything after
          the magic and before the trailing checksum.

Flow:
  1. Recover the keyed byte-transform key via the unauthenticated 0x07
     oracle (send 8 zero bytes -> keystream directly gives the key, since
     T(0)[i] = ROL8(KEY[i%8] + i, 3)).
  2. Authenticate: 0x01(nonce) -> 0x02(challenge) -> 0x03(T(challenge+nonce))
     -> 0x04 success.
  3. Request the flag: 0x05("FLAG") -> 0x05(ciphertext); decrypt with T^-1.

Usage:
  python3 solve.py [host] [port]
"""
import binascii
import os
import socket
import struct
import sys


def crc16(data: bytes) -> int:
    # CRC-16/CCITT-FALSE: poly 0x1021, init 0xFFFF, no reflect, xorout 0.
    return binascii.crc_hqx(data, 0xFFFF) & 0xFFFF


def build(t: int, payload: bytes, ver: int = 1) -> bytes:
    body = bytes([ver, t]) + struct.pack(">H", len(payload)) + payload
    return b"DK" + body + struct.pack(">H", crc16(body))


def recv_exact(s: socket.socket, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = s.recv(n - len(buf))
        if not chunk:
            return buf
        buf += chunk
    return buf


def recv_frame(s: socket.socket, timeout: float = 3.0) -> dict:
    s.settimeout(timeout)
    hdr = recv_exact(s, 6)  # "DK" + ver + type + len(2)
    if len(hdr) < 6:
        raise ConnectionError(f"short header: {hdr!r}")
    plen = struct.unpack(">H", hdr[4:6])[0]
    rest = recv_exact(s, plen + 2)  # payload + crc16
    return {
        "ver": hdr[2],
        "type": hdr[3],
        "payload": rest[:plen],
        "raw": (hdr + rest).hex(),
    }


def send_frame(s: socket.socket, t: int, payload: bytes) -> None:
    s.sendall(build(t, payload))


def rol8(x: int, n: int) -> int:
    return ((x << n) | (x >> (8 - n))) & 0xFF


def ror8(x: int, n: int) -> int:
    return ((x >> n) | (x << (8 - n))) & 0xFF


def transform(data: bytes, key: bytes) -> bytes:
    """T(x)[i] = ROL8(((x[i] ^ KEY[i % 8]) + i) & 0xff, 3)"""
    return bytes(
        rol8(((data[i] ^ key[i % 8]) + i) & 0xFF, 3) for i in range(len(data))
    )


def inverse_transform(data: bytes, key: bytes) -> bytes:
    """T^-1(y)[i] = ((ROR8(y[i], 3) - i) & 0xff) ^ KEY[i % 8]"""
    return bytes(
        ((ror8(data[i], 3) - i) & 0xFF) ^ key[i % 8] for i in range(len(data))
    )


def recover_key(s: socket.socket) -> bytes:
    """Query the 0x07 oracle with 8 zero bytes; the output is the raw
    keystream ROL8(KEY[i]+i, 3), from which KEY is directly invertible."""
    send_frame(s, 0x07, b"\x00" * 8)
    resp = recv_frame(s)
    keystream = resp["payload"]
    key = bytes((ror8(keystream[i], 3) - i) & 0xFF for i in range(8))
    return key


def solve(host: str, port: int) -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))

    key = recover_key(s)
    print(f"[+] recovered transform key = {key.hex()}", file=sys.stderr)

    nonce = os.urandom(4)
    send_frame(s, 0x01, nonce)
    resp = recv_frame(s)
    assert resp["type"] == 0x02, f"expected challenge, got {resp}"
    challenge = resp["payload"]
    print(f"[+] challenge = {challenge.hex()}", file=sys.stderr)

    proof = transform(challenge + nonce, key)
    send_frame(s, 0x03, proof)
    resp = recv_frame(s)
    assert resp["type"] == 0x04, f"auth failed: {resp}"
    print("[+] authenticated", file=sys.stderr)

    send_frame(s, 0x05, b"FLAG")
    resp = recv_frame(s)
    assert resp["type"] == 0x05, f"flag request failed: {resp}"
    ciphertext = resp["payload"]
    print(f"[+] flag ciphertext = {ciphertext.hex()}", file=sys.stderr)

    flag_bytes = inverse_transform(ciphertext, key)
    flag = flag_bytes.decode()
    s.close()
    return flag


if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "ec2-16-146-117-69.us-west-2.compute.amazonaws.com"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 9001
    print(solve(host, port))
