#!/usr/bin/env python3
"""
FOR2 — CSCV-2026 Final (Forensics)

A Windows NTFS "Data" partition (E:) was compromised. The attacker deleted all
data and overwrote free space. A "very important text file" once existed but no
longer does. Its MFT entry was reused (so `fls -d` cannot see it) — the only
place its name and parent directory survive is the NTFS USN journal
($UsnJrnl:$J). This script:

  1. Parses the USN journal (usnjls on inode 39).
  2. Finds `playlist_balladsong.txt` and walks its parent chain to the root.
  3. Recovers the drive letter (E:) from a Recycle Bin $I metadata file.

Usage:
    python3 solve.py            # uses raw.img if present, else extracts raw.E01
    python3 solve.py raw.img    # explicit image path
"""
import ctypes
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
E01 = ROOT / "raw.E01"


def extract_e01(e01: Path, out: Path) -> Path:
    """Extract the raw disk image from the EWF/E01 container via libewf2."""
    lib = ctypes.CDLL("libewf.so.2")
    lib.libewf_handle_initialize.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(ctypes.c_void_p)]
    lib.libewf_handle_initialize.restype = ctypes.c_int
    lib.libewf_handle_open.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_char_p), ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p)]
    lib.libewf_handle_open.restype = ctypes.c_int
    lib.libewf_handle_read_buffer.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_void_p)]
    lib.libewf_handle_read_buffer.restype = ctypes.c_ssize_t
    lib.libewf_handle_seek_offset.argtypes = [ctypes.c_void_p, ctypes.c_longlong, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p)]
    lib.libewf_handle_seek_offset.restype = ctypes.c_longlong
    lib.libewf_handle_get_media_size.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulonglong), ctypes.POINTER(ctypes.c_void_p)]
    lib.libewf_handle_get_media_size.restype = ctypes.c_int

    h = ctypes.c_void_p(); err = ctypes.c_void_p()
    assert lib.libewf_handle_initialize(ctypes.byref(h), ctypes.byref(err)) == 1
    fnames = (ctypes.c_char_p * 1)(str(e01).encode())
    assert lib.libewf_handle_open(h, fnames, 1, 1, ctypes.byref(err)) == 1
    size = ctypes.c_ulonglong()
    lib.libewf_handle_get_media_size(h, ctypes.byref(size), ctypes.byref(err))

    lib.libewf_handle_seek_offset(h, 0, 0, ctypes.byref(ctypes.c_void_p()))
    CHUNK = 1 << 20
    done = 0
    with open(out, "wb") as f:
        while done < size.value:
            n = min(CHUNK, size.value - done)
            buf = ctypes.create_string_buffer(n)
            r = lib.libewf_handle_read_buffer(h, buf, n, ctypes.byref(ctypes.c_void_p()))
            if r <= 0:
                break
            f.write(buf.raw[:r])
            done += r
    return out


def get_usn_entries(image: Path):
    """Parse `usnjls -f ntfs <image> 39` -> list of (entry, seq, parent, pseq, reason, name)."""
    out = subprocess.run(["usnjls", "-f", "ntfs", str(image), "39"],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.splitlines():
        m = re.match(r"^(\d+)-(\d+)\s+(\d+)-(\d+)\s+[\d.]+\s+(.*?)\s+([^\s]+)$", line)
        if m:
            ent, seq, parent, pseq, reason, name = m.groups()
            rows.append((int(ent), int(seq), int(parent), int(pseq), reason, name))
    return rows


def main() -> None:
    image = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if image is None or not image.exists():
        image = ROOT / "raw.img"
        if not image.exists():
            print("[*] extracting raw.E01 -> raw.img (6.6 GiB, one-time)")
            extract_e01(E01, image)
    if not image.exists():
        raise SystemExit("[-] no image available")

    rows = get_usn_entries(image)

    # Map (entry, seq) -> name, and remember the first parent ref per entry.
    name_at = {}
    parent_at = {}
    for ent, seq, parent, pseq, reason, name in rows:
        key = (ent, seq)
        if key not in name_at:
            name_at[key] = name
        if key not in parent_at:
            parent_at[key] = (parent, pseq)

    target = next(k for k, n in name_at.items() if n == "playlist_balladsong.txt")

    # Walk up the parent chain to the NTFS root (entry 5).
    chain = []
    cur = target
    while True:
        chain.append(name_at[cur])
        parent = parent_at[cur]
        if parent == (5, 5):
            break
        cur = parent
        if len(chain) > 64:
            raise SystemExit("[-] parent chain too deep")
    chain.reverse()

    # Drive letter from the Recycle Bin $I metadata (inode 124 -> $ITRUADM.xlsx).
    idata = subprocess.run(["icat", str(image), "124"], capture_output=True, check=True).stdout
    pathlen = int.from_bytes(idata[24:28], "little")
    orig_path = idata[28:28 + pathlen * 2].decode("utf-16-le").rstrip("\x00")
    drive = orig_path.split(":")[0] + ":"

    full = drive + "\\" + "\\".join(chain)
    print(f"[+] deleted text file   : playlist_balladsong.txt")
    print(f"[+] reconstructed path  : {full}")
    print(f"[+] FLAG: CSCV2026{{{full}}}")


if __name__ == "__main__":
    main()
