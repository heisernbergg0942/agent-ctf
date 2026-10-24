#!/usr/bin/env python3
"""
CSCV 2026 Final - REV01 solver / analysis toolkit.

Status: NOT SOLVED (see writeup.md for the full account).

This script reproduces the static-analysis findings against chall.exe:
  - decodes every XOR-obfuscated string embedded in the binary
  - recomputes the "obfuscated integer constant" helper used throughout
    the binary (it always collapses to a^b because the runtime key it
    XORs with is a .bss global that is read but never written -> 0)
  - shows the reconstructed network handshake packet layout

It does NOT print a flag. The real blocker (per the follow-up session in
writeup.md) is NOT the OpenCL.dll hardware fingerprint we originally
suspected -- that gate is satisfiable under Wine using Wine's own bundled
opencl.dll stub, and chall.exe runs to a clean, voluntary exit with it.
The actual send-or-don't-send decision (and the algorithm for responding
to the live server's unsolicited 24-byte nonce banner) lives inside a
1.6MB flattened, Mixed-Boolean-Arithmetic-obfuscated function that was not
fully reversed in the time available. See writeup.md, "Where it's
blocked" and "Follow-up session".

Usage:
    python3 solve.py /path/to/chall.exe
"""
import sys
import struct

try:
    import pefile
except ImportError:
    pefile = None


def xor_decode(buf: bytes) -> bytes:
    """fcn.140001480: out[i] = src[i] ^ ((i*37 - 91) & 0xff)"""
    out = bytearray()
    for i, b in enumerate(buf):
        k = (i * 37 - 91) & 0xFF
        out.append(b ^ k)
    return bytes(out)


def mix_const(a: int, b: int) -> int:
    """
    fcn.140001cc7(a, b):
        v = a ^ b
        return v + (helper(v) & g_seed)
    g_seed lives in .bss at 0x140e85040 and is only ever *read*
    (no xref writes anywhere in the binary), so it is statically 0.
    => mix_const(a, b) == a ^ b always, for every build of this binary.
    This function exists purely to disguise small integer literals
    (byte offsets, lengths) as "mixed" 32-bit magic constants.
    """
    return (a ^ b) & 0xFFFFFFFF


# Embedded 128-bit constant, recovered from the .rdata table that main()
# XORs each dword with 0x5a3c1e78 before passing &array as arg5 to the
# giant protocol function at 0x1409e3bb3 (very likely the shared
# symmetric key used for the network handshake -- these are classic
# programmer "magic number" placeholders, not hardware-derived):
#   0xCAF3BABE 0x0BADF00D 0xFEED5EED 0xDEADC0DE
# NOTE: tried as an AES-128 key (all byte/word orderings, ECB) and as an
# RC4 key against the two 24-byte server banners the user captured live
# -- no obviously-structured plaintext came out in either case, so this
# is a strong *lead*, not a confirmed answer.
HANDSHAKE_KEY_WORDS = [0xCAF3BABE, 0x0BADF00D, 0xFEED5EED, 0xDEADC0DE]


# Known (va, length) pairs for every call to the string-decoder
# fcn.140001480, found via a full E8-call-target scan of .text.
KNOWN_STRINGS = {
    0x140e82038: 9,    # default host
    0x140e82041: 5,    # default port
    0x140e82010: 10,   # "OpenCL.dll"
    0x140e82020: 10,   # "ws2_32.dll"
    0x140e8202a: 5,    # "Intel"  (CPU vendor-string gate)
    0x140e8202f: 2,    # "k0"
    0x140e82031: 2,    # "k1"
    0x140e82046: 2,    # "k2"
    0x140e82048: 2,    # "k3"
}


def va_to_off(pe, va):
    return pe.get_offset_from_rva(va - pe.OPTIONAL_HEADER.ImageBase)


def main():
    if len(sys.argv) < 2:
        print("usage: solve.py <chall.exe>")
        sys.exit(1)

    path = sys.argv[1]
    data = open(path, "rb").read()

    if pefile is None:
        print("[-] pefile not installed, cannot map VA->file offset")
        sys.exit(1)

    pe = pefile.PE(path, fast_load=True)

    print("[*] Decoding all known embedded XOR strings:")
    for va, n in KNOWN_STRINGS.items():
        off = va_to_off(pe, va)
        raw = data[off:off + n]
        dec = xor_decode(raw)
        print(f"    0x{va:x} ({n:2d} bytes) -> {dec!r}")

    print()
    print("[*] Embedded handshake key candidate (XORed .rdata table ^ 0x5a3c1e78):")
    for w in HANDSHAKE_KEY_WORDS:
        print(f"    0x{w:08x}")
    print("    (not confirmed against live traffic -- see writeup.md)")
    print()

    print("[*] mix_const sanity check (should always equal a^b):")
    pairs = [
        (0x2a56e224, 0x2a56e224),
        (0x8b8f649f, 0x8b8f649b),
        (0x69c79f56, 0x69c79f5e),
        (0xcf3c1109, 0xcf3c1105),
        (0xad748bc0, 0xad748bd0),
        (0x02ad0dbb, 0x02ad0daa),
    ]
    for a, b in pairs:
        print(f"    mix_const(0x{a:08x}, 0x{b:08x}) = 0x{mix_const(a,b):x}")

    print()
    print("[*] Reconstructed outbound handshake packet layout "
          "(built in fcn.140002dd9 / main):")
    print("""
    offset  size  field
    ------  ----  -----------------------------------------------
    0x00    4     OpenCL.dll in-memory PE header field #1 (u32 LE)
    0x04    4     OpenCL.dll in-memory PE header field #2 (u32 LE)
    0x08    4     OpenCL.dll in-memory PE header field #3 (u32 LE)
    0x0C    4     OpenCL.dll in-memory PE header field #4 (u32 LE)
    0x10    1     length byte L (clamped to 0..0xAF)
    0x11    L     raw copy of OpenCL.dll's IMAGE_NT_HEADERS64 (<=0x80
                  bytes), truncated/padded to L bytes
    """)

    print("[!] NOT SOLVED: chall.exe can be made to run to a clean, voluntary")
    print("    exit under Wine (LoadLibraryA('OpenCL.dll') + PE-header")
    print("    extraction both succeed, using Wine's own bundled opencl.dll")
    print("    stub -- no real GPU needed) and it STILL never transmits a")
    print("    single byte on the connected socket. The actual send-gate and")
    print("    the algorithm for responding to the live server's 24-byte")
    print("    nonce banner live inside a 1.6MB flattened + MBA-obfuscated")
    print("    function (0x1409e3bb3) that was not fully reversed. See")
    print("    writeup.md, 'Follow-up session' and 'Where it's blocked'.")
    print()
    print("    No '[+] FLAG: CSCV2026{...}' line will be printed by this")
    print("    script.")


if __name__ == "__main__":
    main()
