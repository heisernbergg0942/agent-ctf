#!/usr/bin/env python3
"""Akaza (FlagYard, Reversing, hard) -- recover the 32-char key from the
prime-exponent-vector table embedded in Akaza.exe.

The binary (control-flow flattened) does, for each of 16 pairs of input chars:
    v = inp[2i] << 8 | inp[2i+1]
    exp[3476] = {0}                      # uint16 exponent vector
    for j in range(3476):
        while v % primes[j] == 0: v //= primes[j]; exp[j] += 1
    ok &= memcmp(exp, TABLE[i], 0xd94) == 0
All 16 must match -> prints "Flag: FlagY{<input>}".

So each pair's value is simply prod(primes[j]**TABLE[i][j]).
"""
import struct, sys, os

EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extracted", "Akaza.exe")

# PE: .rdata paddr 0x3000/vaddr 0x140003000 ; .data paddr 0x6000/vaddr 0x140006000
PRIMES_OFF = 0x3280          # VA 0x140003280, 3476 uint16
TABLE_OFF  = 0x6080          # VA 0x140006080, 16 blocks of 0x1b28 bytes
NPRIMES    = 0xD94           # 3476
STRIDE     = 0x1B28          # 6952 = 3476 * 2
NPAIRS     = 16
CMP_WORDS  = 0xD94 // 2      # memcmp length is 0xd94 *bytes* -> 1738 words

def main():
    blob = open(EXE, "rb").read()

    primes = list(struct.unpack_from("<%dH" % NPRIMES, blob, PRIMES_OFF))
    assert primes[:5] == [2, 3, 5, 7, 11], primes[:5]

    flag_chars = []
    for i in range(NPAIRS):
        exps = struct.unpack_from("<%dH" % NPRIMES, blob, TABLE_OFF + i * STRIDE)
        v = 1
        for j, e in enumerate(exps[:CMP_WORDS]):
            if e:
                v *= primes[j] ** e
        hi, lo = v >> 8, v & 0xFF
        assert v < 0x10000 and 0x20 <= hi < 0x7F and 0x20 <= lo < 0x7F, (i, v)
        flag_chars += [chr(hi), chr(lo)]

    key = "".join(flag_chars)
    assert len(key) == 32, len(key)

    # the two XOR-0x44 obfuscated strings, for completeness
    def deob(off):
        n = blob[off]
        return bytes(b ^ 0x44 for b in blob[off + 1:off + 1 + n]).decode()
    print("[*] prompt  :", deob(0x6040))
    print("[*] success :", deob(0x6068))
    print("[*] fail    :", deob(0x6058))
    print("[*] key     :", key)
    print("[+] FLAG: FlagY{%s}" % key)

if __name__ == "__main__":
    main()
