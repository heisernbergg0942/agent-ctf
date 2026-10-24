#!/usr/bin/env python3
"""
vLAB Operation Chimera — Phase 3: Dissection (REV)
Target: 172.17.2.12, /opt/chimera/agent (stripped PIE ELF64)

The binary builds a keystream from a 32-bit xorshift-like PRNG seeded by
a constant derived at 0x112c-0x113d:
    cmp eax, 1       ; eax is 0 (xor eax,eax before the call at 0x1118)
    sbb eax, eax     ; eax < 1  ->  CF=1  ->  eax = -1 = 0xFFFFFFFF
    and eax, 0x32ab4e57
    sub eax, 0x29bcc6b4        ; seed = 0x08ee87a3

then for each of the 0x29 encoded bytes at file offset 0x20a0 (.rodata):
    edx = eax << 7;  eax ^= edx
    edx = eax >> 9;  eax ^= edx
    eax -= 0x61c8864f
    edx = eax << 11; eax ^= edx
    byte = enc_byte ^ (eax & 0xff)

This directly yields the flag; the later FNV1a hash check (0x1177-0x11a2)
only decides which banner string the binary prints and does not gate the
decode above — run the real strings/known-plaintext check, not guesswork.
"""
import sys

ENC_OFFSET = 0x20a0
ENC_LEN = 0x29
SEED = ((0xFFFFFFFF & 0x32ab4e57) - 0x29bcc6b4) & 0xFFFFFFFF  # 0x08ee87a3


def decode(path="agent"):
    data = open(path, "rb").read()
    enc = data[ENC_OFFSET:ENC_OFFSET + ENC_LEN]

    eax = SEED
    out = bytearray()
    for b in enc:
        edx = (eax << 7) & 0xFFFFFFFF
        eax ^= edx; eax &= 0xFFFFFFFF
        edx = (eax >> 9) & 0xFFFFFFFF
        eax ^= edx; eax &= 0xFFFFFFFF
        eax = (eax - 0x61c8864f) & 0xFFFFFFFF
        edx = (eax << 11) & 0xFFFFFFFF
        eax ^= edx; eax &= 0xFFFFFFFF
        out.append(b ^ (eax & 0xFF))
    return bytes(out)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "agent"
    flag = decode(path)
    print(f"[+] FLAG: {flag.decode(errors='replace')}")
