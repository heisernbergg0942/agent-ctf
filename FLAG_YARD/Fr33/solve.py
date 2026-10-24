#!/usr/bin/env python3
"""
Fr33 FlagYard Keygen
Reverse-engineered from Fr33.exe

Algorithm:
1. Username must be exactly 8 chars
2. Key format: XXXXXXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX (hex)
3. Username bytes are split into 4 buffers:
   - buf1 = u[0], u[2], u[4]        (even-indexed of first 6)
   - buf2 = u[1], u[3], u[5]        (odd-indexed of first 6)
   - buf3 = u[6], u[7]              (last 2 bytes)
   - buf4 = u[0..7]                 (full username)
4. Each buffer is hashed with MurmurHash3_x86_32 (seed=0)
5. The 4 hashes form the serial key
"""
import struct

def murmur3_32(data, seed=0):
    """MurmurHash3_x86_32"""
    c1, c2 = 0xcc9e2d51, 0x1b873593
    h = seed & 0xFFFFFFFF
    length = len(data)

    # Body
    for i in range(length // 4):
        k = struct.unpack_from('<I', data, i * 4)[0]
        k = (k * c1) & 0xFFFFFFFF
        k = ((k << 15) | (k >> 17)) & 0xFFFFFFFF
        k = (k * c2) & 0xFFFFFFFF
        h ^= k
        h = ((h << 13) | (h >> 19)) & 0xFFFFFFFF
        h = (h * 5 + 0xe6546b64) & 0xFFFFFFFF

    # Tail
    tail = length & 3
    idx = (length // 4) * 4
    k = 0
    if tail >= 3: k ^= data[idx + 2] << 16
    if tail >= 2: k ^= data[idx + 1] << 8
    if tail >= 1:
        k ^= data[idx]
        k = (k * c1) & 0xFFFFFFFF
        k = ((k << 15) | (k >> 17)) & 0xFFFFFFFF
        k = (k * c2) & 0xFFFFFFFF
        h ^= k

    # Finalization (fmix32)
    h ^= length
    h ^= h >> 16; h = (h * 0x85ebca6b) & 0xFFFFFFFF
    h ^= h >> 13; h = (h * 0xc2b2ae35) & 0xFFFFFFFF
    h ^= h >> 16
    return h

def keygen(username):
    assert len(username) == 8, "Username must be exactly 8 characters"
    u = username.encode()
    buf1 = bytes([u[0], u[2], u[4]])
    buf2 = bytes([u[1], u[3], u[5]])
    buf3 = bytes([u[6], u[7]])
    buf4 = bytes(u)
    return "-".join(f"{murmur3_32(b, 0):08x}" for b in [buf1, buf2, buf3, buf4])

username = "DYSTOPIA"
key = keygen(username)
print(f"Username: {username}")
print(f"Serial:   {key}")
print(f"\n[+] FLAG: FlagY{{{key}}}")
