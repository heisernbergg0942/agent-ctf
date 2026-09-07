#!/usr/bin/env python3
"""Reference solver for 'The Human Firewall'.

This script does everything a reverser's tooling *can* do:
  1. Algebraically inverts the license-key arithmetic chain (recovered by
     reading the disassembly of the stripped binary in Ghidra/radare2 --
     the constants below are exactly what you'd find there).
  2. Runs the binary with the correct license key, in a way that does not
     trigger the self-ptrace anti-debug check, so it writes a real
     (non-garbled) captcha.png.

It deliberately does NOT try to OCR captcha.png. That step is the one
this challenge is actually testing, and it's on you: open captcha.png,
read the distorted text, and type it in when prompted.

Usage:
    python3 solve.py [path/to/human_firewall]
"""
import subprocess
import sys
import os

MASK64 = (1 << 64) - 1

# Recovered from the disassembly (see writeup.md for how):
C1 = 0x243F6A8885A308D3
C2 = 0x13198A2E03707344
C3 = 0xA24BAED4963EE407
ROT_R = 29
C4 = 0x452821E638D01377


def rotr64(x, r):
    x &= MASK64
    return ((x >> r) | (x << (64 - r))) & MASK64


def recover_license_key(target: int) -> int:
    # Invert, in reverse order:
    #   result = rotl(( (x + C1) ^ C2 ) * C3, ROT_R) ^ C4
    t4 = target ^ C4
    t3 = rotr64(t4, ROT_R)
    inv_c3 = pow(C3, -1, 1 << 64)  # C3 is odd -> invertible mod 2**64
    t2 = (t3 * inv_c3) & MASK64
    t1 = t2 ^ C2
    x = (t1 - C1) & MASK64
    return x


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else "../dist/human_firewall"
    if os.path.sep not in binary:
        binary = os.path.join(".", binary)
    if not os.path.exists(binary):
        print(f"[-] {binary} not found", file=sys.stderr)
        sys.exit(1)

    # You get LICENSE_TARGET (and C1..C4, ROT_R) by reading the disassembly
    # -- it's a plain comparison against a stored 64-bit constant. Paste
    # whatever you found here:
    target = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x0  # <-- fill in
    if target == 0:
        print("[-] pass LICENSE_TARGET (hex) as argv[2], recovered from the disassembly")
        sys.exit(1)

    license_key = recover_license_key(target)
    print(f"[+] recovered license key: {license_key:016X}")

    print("[*] running the binary with the recovered key (no debugger attached)...")
    proc = subprocess.Popen(
        [binary, f"{license_key:016X}"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )

    # Read whatever's been flushed so far (the prompt has no trailing
    # newline, so readline() would block forever waiting for one).
    import os as _os
    chunk = _os.read(proc.stdout.fileno(), 4096).decode(errors="replace")
    print(chunk, end="")
    if "Invalid license key" in chunk:
        proc.wait()
        return

    print("\n[*] Open captcha.png now (it was just written to the current directory).")
    answer = input("What does it say? > ").strip()

    remaining, err = proc.communicate(answer + "\n")
    print(remaining)
    if err:
        print(err, file=sys.stderr)


if __name__ == "__main__":
    main()
