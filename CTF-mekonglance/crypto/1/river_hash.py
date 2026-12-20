"""River-hash reference implementation: the exact bytes and digests."""

import hashlib

BLOCK_BYTES = 16
DOMAIN = b"LMC/H1/river-hash/v1\x00"
WIDTHS = (32, 36, 40)


def validate_parameters(salt: bytes, bits: int) -> None:
    if type(salt) is not bytes or len(salt) != 16:
        raise ValueError("salt must be exactly 16 bytes")
    if type(bits) is not int or bits not in WIDTHS:
        raise ValueError("bits must be 32, 36, or 40")


def compress(state: int, block: bytes, salt: bytes, bits: int) -> int:
    validate_parameters(salt, bits)
    if type(state) is not int or not 0 <= state < 1 << bits:
        raise ValueError("state outside chaining-state range")
    if type(block) is not bytes or len(block) != BLOCK_BYTES:
        raise ValueError("block must be exactly 16 bytes")
    encoded = DOMAIN + salt + bytes([bits]) + state.to_bytes(8, "big") + block
    return int.from_bytes(hashlib.sha256(encoded).digest()[:8], "big") >> (64 - bits)


def padded(message: bytes) -> bytes:
    if type(message) is not bytes or len(message) >= 1 << 61:
        raise ValueError("message must be bytes with length below 2**61")
    zeros = (-(len(message) + 1 + 8)) % BLOCK_BYTES
    return message + b"\x80" + bytes(zeros) + (8 * len(message)).to_bytes(8, "big")


def digest(message: bytes, salt: bytes, bits: int) -> str:
    validate_parameters(salt, bits)
    state = 0
    data = padded(message)
    for offset in range(0, len(data), BLOCK_BYTES):
        state = compress(state, data[offset : offset + BLOCK_BYTES], salt, bits)
    return f"{state:0{bits // 4}x}"
