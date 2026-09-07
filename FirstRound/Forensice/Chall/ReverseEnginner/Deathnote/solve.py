#!/usr/bin/env python3
from binascii import unhexlify
import subprocess
import sys

# Correct branch constants (normal, non-ptrace execution). The earlier Light/Kira
# branch prints a decoy: MPTC{d34th_n0t3_wr0ng_p4g3_uwu}.
TABLE_HEX = (
    '235f9b2299da96f4a837dc3f863d46b0d56db83ed1dee7941d915a39f3abba02'
    '26c91fc341fd90b3c11611a4e8053c68ede24d834355c232fcfbac105912ee0'
    'cdbfa4e7454c82e3a42f0e07d65d3ffef20b525069fbd7a4a58c67cb953'
    '7fdf085121452c4bf66f349c0709a1608aad64cf01d970b43628d68b8e66a2'
    '85355e5c8f976b4f71a7f1d8f75d30829d4cce046ec00e612777337e935'
    '0e51b80ae19720f677673b787d0cbf262c58c8de3572a5b18781c630beb'
    '13e99e92c7311452e62ba9f91e1ae1dd15d295a3affe3b176c7b98cc89'
    'eccd40bf9aaa492f79d72d81f50da6e44788f8ea24c4d45603007584a0'
    'bcb23844b6bb0ab1be4869a5296aca'
)
XORPAD_HEX = (
    'ee7a2eff5ea026ad3a95393f8f735331291720be931c0be31bdf415ccb7d3016'
    '271c961c62cfad7733c4afb23669991bc6e827bc002ed462c0e6de9896f543'
    '0103d88281173ca5e77d5b3acea3328b94b37da5539ab754e8041d5500b'
    '6d8113c509537fec917a3f25eeaf1860b597ce48c7161f95dfe7c70bbdfd'
    '1bd7df86f48a1c23b3a719b624ffa9dd00508a53196274ef0ffa2f6e08f'
    '4f0edac86fdd7839397335af897b4fb5fb63c098ea554464733e59e5'
)
SHIFTS_HEX = '12070f120305'
TARGET_HEX = 'f629dc320b67e4cf3856ef19b38cd05cb255d08be2cedc4fbe585bf8e7ce'


def transform(buf: bytes, table: bytes, xorpads: bytes, shifts: bytes) -> bytes:
    a = bytearray(buf)
    n = len(a)
    for rnd in range(6):
        for i, b in enumerate(a):
            a[i] = table[b]
        for i in range(1, n):
            a[i] = (a[i] + a[i - 1]) & 0xff
        for i in range(n - 2, -1, -1):
            a[i] = (a[i] + a[i + 1]) & 0xff
        s = shifts[rnd] % n
        a = bytearray(a[(i + s) % n] for i in range(n))
        for i in range(n):
            a[i] ^= xorpads[rnd * n + i]
    return bytes(a)


def invert(target: bytes, table: bytes, xorpads: bytes, shifts: bytes) -> bytes:
    inv = [0] * 256
    for i, b in enumerate(table):
        inv[b] = i
    a = bytearray(target)
    n = len(a)
    for rnd in range(5, -1, -1):
        for i in range(n):
            a[i] ^= xorpads[rnd * n + i]
        s = shifts[rnd] % n
        a = bytearray(a[(i - s) % n] for i in range(n))
        for i in range(n - 1):
            a[i] = (a[i] - a[i + 1]) & 0xff
        for i in range(n - 1, 0, -1):
            a[i] = (a[i] - a[i - 1]) & 0xff
        for i, b in enumerate(a):
            a[i] = inv[b]
    return bytes(a)


def main() -> None:
    table = unhexlify(TABLE_HEX)
    xorpads = unhexlify(XORPAD_HEX)
    shifts = unhexlify(SHIFTS_HEX)
    target = unhexlify(TARGET_HEX)
    flag = invert(target, table, xorpads, shifts)
    assert transform(flag, table, xorpads, shifts) == target
    print('[+] FLAG:', flag.decode())

    if len(sys.argv) > 1:
        try:
            out = subprocess.check_output([sys.argv[1]], input=flag + b'\n', timeout=2)
        except subprocess.TimeoutExpired as e:
            out = e.output or b''
        assert flag in out
        print('[+] binary verification: ok')


if __name__ == '__main__':
    main()

