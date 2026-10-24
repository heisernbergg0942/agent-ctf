#!/usr/bin/env python3
"""
POCTF 2026 Wave 3 - "What Goes Unwritten" (Forensics, MDMP carving)

A Windows minidump (MDMP) of Firefox. The 16-char base32 session token lives
only in memory, split across a 4 KiB page boundary, so no linear string scan
ever sees 16 consecutive base32 characters. The two fragments are flagged with
the heap marker 0xDEADB0BA (bytes ba b0 ad de) immediately before each
UTF-16LE string.

Chain: parse MDMP -> Memory64ListStream -> map file offsets to VAs ->
find 0xDEADB0BA-marked chunks -> decode UTF-16LE strings -> take base32
fragments -> order by VA -> concatenate.

Usage:  python3 solve.py <dump.dmp> [--all]
"""
import argparse
import re
import struct
import sys

B32 = re.compile(r"[A-Z2-7]{4,}")
MARKER = b"\xba\xb0\xad\xde"  # 0xDEADB0BA little-endian


def parse_mdmp(d):
    """Return list of (type, size, rva) stream directory entries."""
    sig, ver, ns, dirrva, chk, ts, flags = struct.unpack("<4sIIIIIQ", d[:32])
    if sig != b"MDMP":
        sys.exit("[-] not an MDMP file")
    return [struct.unpack("<III", d[dirrva + i * 12: dirrva + i * 12 + 12])
            for i in range(ns)]


def build_va_map(d, entries):
    """Return (ranges, base_file_off) from the Memory64ListStream."""
    for st, sz, rva in entries:
        if st == 9:
            nranges, base = struct.unpack("<QQ", d[rva:rva + 16])
            o, cur = rva + 16, base
            out = []
            for _ in range(nranges):
                va, sz2 = struct.unpack("<QQ", d[o:o + 16])
                o += 16
                out.append((va, sz2, cur))
                cur += sz2
            return out, base
    sys.exit("[-] no Memory64ListStream")


def va_of(foff, ranges):
    for va, sz2, cur in ranges:
        if cur <= foff < cur + sz2:
            return va + (foff - cur)
    return None


def read_utf16z(d, off, limit=512):
    out = bytearray()
    i = off
    while i + 1 < len(d) and len(out) < limit * 2:
        ch = d[i:i + 2]
        if ch == b"\x00\x00":
            break
        out += ch
        i += 2
    return out.decode("utf-16-le", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dump")
    ap.add_argument("--all", action="store_true",
                    help="also dump every marked chunk string")
    args = ap.parse_args()

    d = open(args.dump, "rb").read()
    entries = parse_mdmp(d)
    ranges, base = build_va_map(d, entries)
    print(f"[*] {args.dump}: {len(d)} bytes, {len(ranges)} memory ranges, "
          f"data base file offset {hex(base)}")

    hits = []
    i = d.find(MARKER)
    while i != -1:
        va = va_of(i, ranges)
        s = read_utf16z(d, i + 4)
        if va is not None and s:
            hits.append((va, i, s))
        i = d.find(MARKER, i + 1)

    print(f"[*] 0xDEADB0BA-marked chunks: {len(hits)}")
    frags = []
    for va, off, s in sorted(hits):
        print(f"    VA {va:#014x}  {s!r}")
        if args.all:
            continue
    # extract base32 runs from each chunk, keep order by VA
    for va, off, s in sorted(hits):
        for m in B32.finditer(s):
            frags.append((va, m.group()))
    # first halves appear as "sessionRestoreToken:XXXX"; strip labels by
    # taking every distinct 8-char fragment in VA order
    seen, ordered = set(), []
    for va, f in frags:
        if f not in seen:
            seen.add(f)
            ordered.append(f)
    print(f"[*] base32 fragments (VA order): {ordered}")

    # join fragments into candidate tokens of length 16
    cands = []
    acc = ""
    for f in ordered:
        acc += f
        if len(acc) >= 16:
            cands.append(acc[:16])
            acc = ""
    if acc:
        cands.append(acc)
    cands = [c for c in cands if re.fullmatch(r"[A-Z2-7]{16}", c)]

    if not cands:
        print("[-] no 16-char base32 token assembled")
        return 1
    print(f"[+] TOKEN: {cands[0]}")
    if len(cands) > 1:
        print(f"[*] alternates: {cands[1:]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
