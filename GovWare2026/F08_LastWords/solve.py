#!/usr/bin/env python3
"""
F08 Last Words (GovWare2026 Final Round, Advanced+)

A VHF-paging-band, two-level-FSK, 3.7s WAV is a POCSAG1200 page recorded with
inverted polarity (multimon-ng needs -i to sync). The decoded alpha text ends
in a base64 "SEALED" blob; XOR it with the ASCII capcode address the page was
sent to ("the address the page was sent to is part of the record") to recover
the flag.

Usage:
  python3 solve.py intercept.wav
"""
import base64
import subprocess
import re
import sys


def decode_pocsag(wav_path):
    raw = subprocess.run(["ffmpeg", "-y", "-i", wav_path, "-f", "s16le",
                           "-ar", "22050", "-ac", "1", "-"],
                          capture_output=True, check=True).stdout
    out = subprocess.run(
        ["multimon-ng", "-a", "POCSAG1200", "-i", "-p", "-f", "alpha", "-t", "raw", "-"],
        input=raw, capture_output=True, text=False).stdout.decode(errors="replace")
    return out


def main():
    wav_path = sys.argv[1] if len(sys.argv) > 1 else "intercept.wav"
    out = decode_pocsag(wav_path)
    print(out)

    m = re.search(r"Address:\s*(\d+)", out)
    address = m.group(1)
    print(f"[*] capcode address: {address}")

    b64 = re.search(r"SEALED\s+(\S+)\s+ENDS", out).group(1)
    raw = base64.b64decode(b64)
    key = address.encode()
    flag = bytes(b ^ key[i % len(key)] for i, b in enumerate(raw))
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
