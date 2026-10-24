#!/usr/bin/env python3
"""
POCTF 2026 Wave 3 - "Panoptican" (REV 300)

Static solve: the authorization code never depends on the submitted image.

Stripped PIE, main() :
  - fscanf "P5", requires width==32, height==32, maxval==255, reads 1024 bytes
  - SSD against a 32x32 reference at .rodata+0xf0 (0x20f0), MATCH if <= 0x7d0
  - on match, for i in 0..127:  auth[i] = key[i] ^ ref[i]
      key = .rodata+0x70 (0x2070, 128 bytes)
      ref = .rodata+0xf0 (0x20f0, 1024 bytes)
  - prints "AUTH: %s"

So the code is recoverable with two memory reads and one XOR; the enrolled
reference is a synthetic 32x32 face avatar (9 posterized gray levels).

Usage: python3 solve.py panoptican
"""
import argparse
import sys

KEY_OFF = 0x2070
REF_OFF = 0x20F0
REF_LEN = 0x400
AUTH_LEN = 0x80
MATCH_THRESHOLD = 0x7D0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("binary", default="panoptican", nargs="?")
    args = ap.parse_args()

    d = open(args.binary, "rb").read()
    # .rodata vaddr == file offset for this ELF (0x2000)
    key = d[KEY_OFF:KEY_OFF + AUTH_LEN]
    ref = d[REF_OFF:REF_OFF + REF_LEN]
    if len(key) != AUTH_LEN or len(ref) != REF_LEN:
        sys.exit("[-] binary too small / unexpected layout")

    auth = bytes(k ^ r for k, r in zip(key, ref[:AUTH_LEN]))
    code = auth.split(b"\x00")[0].decode("latin-1")

    print(f"[*] key @0x{KEY_OFF:x} ({AUTH_LEN} B), reference @0x{REF_OFF:x} "
          f"({REF_LEN} B, match threshold SSD<={MATCH_THRESHOLD})")
    print(f"[*] enrolled reference: 32x32, {len(set(ref))} distinct gray levels "
          f"{sorted(set(ref))}")

    # ASCII view of the enrolled face
    levels = sorted(set(ref))
    ramp = " .:-=+*#%@"
    sym = {v: ramp[i] for i, v in enumerate(levels)}
    print("[*] enrolled reference image:")
    for y in range(32):
        print("      " + "".join(sym[ref[y * 32 + x]] for x in range(32)))

    print(f"[+] FLAG: {code}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
