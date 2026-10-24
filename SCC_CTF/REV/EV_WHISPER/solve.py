#!/usr/bin/env python3
"""
EV_WHISPER - WHISPER Beacon
Sentinel Directorate / WARDEN

Reverse-engineered WHSP binary protocol client. Completes a live session
against the beacon and captures the sealed token off the wire.

Usage:
    python3 solve.py [host] [port] [binary]
Default: ec2-44-252-47-219.us-west-2.compute.amazonaws.com 9002 ./whisper
"""
import socket
import struct
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "ec2-44-252-47-219.us-west-2.compute.amazonaws.com"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 9002
BIN = sys.argv[3] if len(sys.argv) > 3 else "./whisper"

# ---- constants lifted from the binary (vaddr 0x4020a0 / 0x4021a0) ----
_b = open(BIN, "rb").read()
SBOX = _b[0x20A0:0x21A0]
KEY = _b[0x21A0:0x21A8]          # b"SENTINEL"
assert len(SBOX) == 256 and len(KEY) == 8


def rol8(x, n):
    return ((x << n) | (x >> (8 - n))) & 0xFF


def T(state):
    """8-byte transform at 0x4013b0."""
    out = bytearray(8)
    for i in range(8):
        v = rol8(state[i], 3)
        v ^= (i * 0x1f) & 0xFF
        v ^= state[(i + 1) & 7]
        out[i] = SBOX[v]
    return bytes(out)


def xorb(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


class Beacon:
    def __init__(self, host, port):
        self.s = socket.create_connection((host, port), timeout=10)

    def _recv(self, n):
        buf = b""
        while len(buf) < n:
            c = self.s.recv(n - len(buf))
            if not c:
                raise EOFError("connection closed")
            buf += c
        return buf

    def recv_frame(self):
        hdr = self._recv(8)
        if hdr[:4] != b"WHSP" or hdr[4] != 0x01:
            raise ValueError(f"bad header {hdr.hex()}")
        typ = hdr[5]
        ln = struct.unpack(">H", hdr[6:8])[0]
        payload = self._recv(ln) if ln else b""
        chk = self._recv(1)[0]
        if chk != (sum(payload) & 0xFF):
            raise ValueError(f"bad checksum type={typ:#x}")
        return typ, payload

    def send_frame(self, typ, payload=b""):
        hdr = b"WHSP" + bytes([0x01, typ]) + struct.pack(">H", len(payload))
        self.s.sendall(hdr + payload + bytes([sum(payload) & 0xFF]))


def main():
    bc = Beacon(HOST, PORT)
    print(f"[*] banner: {bc.recv_frame()}")
    bc.send_frame(0x01, b"")                       # knock

    typ, nonce = bc.recv_frame()                   # 0x81 challenge
    print(f"[*] challenge type={typ:#x} nonce={nonce.hex()}")
    ks = T(T(xorb(nonce, KEY)))                    # answer = T(T(nonce ^ KEY))
    bc.send_frame(0x02, ks)
    print(f"[*] answer sent: {ks.hex()}")

    print(f"[*] ack: {bc.recv_frame()}")           # 0x82 OK
    bc.send_frame(0x03, b"\x07")                   # release byte 0x07

    typ, enc = bc.recv_frame()                     # 0x83 sealed token
    print(f"[*] sealed token frame type={typ:#x} len={len(enc)}")

    # decrypt: state = T(T(nonce ^ KEY)); per 8-byte block state = T(state)
    state = T(T(xorb(nonce, KEY)))
    out = bytearray()
    for i, c in enumerate(enc):
        if i % 8 == 0:
            state = T(state)
        out.append(c ^ state[i % 8])
    token = out.decode("latin-1")
    print(f"[+] FLAG: {token}")
    return token


if __name__ == "__main__":
    main()
