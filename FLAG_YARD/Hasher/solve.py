import struct

# Hash function derived from the disassembly
def hash_byte(b):
    h = b
    h ^= ((h << 10) & 0xFFFFFFFF)
    h = (h + (h >> 1)) & 0xFFFFFFFF
    h ^= ((h << 3) & 0xFFFFFFFF)
    h = (h + (h >> 5)) & 0xFFFFFFFF
    h ^= ((h << 4) & 0xFFFFFFFF)
    h = (h + (h >> 17)) & 0xFFFFFFFF
    h ^= ((h << 25) & 0xFFFFFFFF)
    result = (h + (h >> 6)) & 0xFFFFFFFF
    return result

# Hardcoded hash values from the binary (39 values)
hashes = [
    0xb99d68d8,  # char 0
    0x4ea585c0,  # char 1
    0x93642e87,  # char 2
    0x052181b4,  # char 3
    0xe8b4cda3,  # char 4
    0x858ac814,  # char 5
    0x45e26648,  # char 6
    0x93642e87,  # char 7
    0xcbba9c51,  # char 8
    0xd659a5a8,  # char 9
    0x9d07d8da,  # char 10
    0x93642e87,  # char 11
    0xf2475372,  # char 12
    0xcbba9c51,  # char 13
    0xd659a5a8,  # char 14
    0x930b26e3,  # char 15
    0xcfef5b0b,  # char 16
    0xea1b9f56,  # char 17
    0x9d07d8da,  # char 18
    0xea1b9f56,  # char 19
    0x70c1a0e1,  # char 20
    0x8288d321,  # char 21
    0x115ea782,  # char 22
    0x45e26648,  # char 23
    0xf4c73ebf,  # char 24
    0x45e26648,  # char 25
    0x93642e87,  # char 26
    0xcbba9c51,  # char 27
    0xd659a5a8,  # char 28
    0x93642e87,  # char 29
    0x9d07d8da,  # char 30
    0xcbba9c51,  # char 31
    0xcfef5b0b,  # char 32
    0x930b26e3,  # char 33
    0x45e26648,  # char 34
    0x93642e87,  # char 35
    0x93642e87,  # char 36
    0x115ea782,  # char 37
    0x303097c9,  # char 38
]

# Build lookup table: hash -> character
hash_to_char = {}
for c in range(256):
    h = hash_byte(c)
    if h not in hash_to_char:
        hash_to_char[h] = []
    hash_to_char[h].append(chr(c))

# Solve
flag = []
for i, h in enumerate(hashes):
    chars = hash_to_char.get(h, [])
    if not chars:
        print(f"No match for char {i} (hash 0x{h:08x})")
        flag.append('?')
    elif len(chars) == 1:
        flag.append(chars[0])
    else:
        # Multiple matches - pick the printable one
        printable = [c for c in chars if c.isprintable()]
        if printable:
            flag.append(printable[0])
        else:
            flag.append(chars[0])

print(f"[+] FLAG: {''.join(flag)}")

# Show ambiguous positions
for i, h in enumerate(hashes):
    chars = hash_to_char.get(h, [])
    if len(chars) > 1:
        printable = [c for c in chars if c.isprintable()]
        if len(printable) > 1:
            print(f"  Char {i}: could be {printable}")
