#!/usr/bin/env python3
"""
POCTF 2026 Wave 1 - "Excavation" (REV-122)

Save format of the fictional RPG "Sepulchure of the Undying":

  12-byte file header : magic 9e e1 c7 21 | 02 00 02 00 | u32le total_size
  payload             : 8-byte repeating XOR, key differs per save file

Payload structure:
  u8 0x01, u32le ?, u8 name_len, name, ~10 bytes stats, u16le item_count,
  then item records:
     u8 0x10, u8 index, u8 f1, u8 f2, u8 name_len, name (UTF-8),
     u8 suffix_char, u8 0x00, description (UTF-8, NUL-terminated)

The token is the acrostic of the base item names in stored index order:
sample1 -> TORCH, sample2 -> SILVERMOON, sample3 -> NIGHTENDSSOON,
team_*  -> the 16-character token.

Key recovery: per residue class (mod 8) pick the XOR byte maximising an
English-plaintext score. 8x256 candidates per file - no brute force.

Usage: python3 solve.py team_1486.sav [sample1.sav ...]
"""
import sys

HEADER = 12
KEY_LEN = 8

# English letter/space frequencies, scaled (space dominates binary noise)
FREQ = {}
for ch, s in [(" ", 18.0), ("e", 9.5), ("t", 7.0), ("a", 6.5), ("o", 6.0),
              ("i", 5.5), ("n", 5.5), ("s", 5.0), ("h", 4.5), ("r", 4.5),
              ("d", 3.5), ("l", 3.5), ("u", 2.5), ("c", 2.5), ("m", 2.5),
              ("f", 2.0), ("w", 2.0), ("g", 2.0), ("y", 2.0), ("p", 2.0),
              ("b", 1.5), ("v", 1.0), ("k", 0.8), ("x", 0.3), ("j", 0.2),
              ("q", 0.2), ("z", 0.1)]:
    FREQ[ord(ch)] = s


def byte_score(c):
    if c in FREQ:
        return FREQ[c]
    if 65 <= c <= 90:                      # uppercase
        return FREQ.get(c + 32, 0.5) * 0.08
    if 48 <= c <= 57:                      # digits
        return 0.5
    if 32 <= c < 127:                      # other printable
        return 1.0
    if c == 0:
        return 0.3
    if c < 0x20:
        return 0.01
    return 0.05


def recover_key(payload, n=KEY_LEN):
    return bytes(
        max(range(256), key=lambda k: sum(byte_score(b ^ k)
                                          for b in payload[r::n]))
        for r in range(n)
    )


def decrypt(path):
    data = open(path, "rb").read()
    assert data[:4] == bytes.fromhex("9ee1c721"), "bad magic"
    total = int.from_bytes(data[8:12], "little")
    payload = data[HEADER:HEADER + total - HEADER]
    key = recover_key(payload)
    return key, bytes(c ^ key[i % KEY_LEN] for i, c in enumerate(payload))


def utf8_str(b):
    """Return decoded str if b is valid UTF-8 text, else None."""
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if s and all(ch.isprintable() for ch in s):
        return s
    return None


def parse_items(plain):
    """Return {index: base_name} for every 0x10-prefixed item record."""
    items = {}
    i = 0
    while i < len(plain) - 6:
        if plain[i] == 0x10:
            idx = plain[i + 1]
            ln = plain[i + 4]
            end = i + 5 + ln
            if 1 <= ln <= 64 and end + 1 < len(plain):
                name = utf8_str(plain[i + 5:end])
                # suffix byte, then NUL, then description
                if name and plain[end + 1] == 0:
                    items.setdefault(idx, name)
                    i = end
                    continue
        i += 1
    return items


def main():
    paths = sys.argv[1:] or ["team_1486.sav"]
    for path in paths:
        key, plain = decrypt(path)
        items = parse_items(plain)
        names = [items[k] for k in sorted(items)]
        acro = "".join(n[0] for n in names)
        print(f"[*] {path}: key={key.hex()} items={len(names)}")
        for k in sorted(items):
            print(f"      [{k:2d}] {items[k]}")
        print(f"[+] acrostic: {acro}")
        if len(acro) == 16:
            print(f"[+] TOKEN: {acro}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
