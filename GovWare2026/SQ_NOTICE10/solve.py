#!/usr/bin/env python3
"""
SQ_NOTICE10 - The Palette That Did Not Change
Sentinel Directorate / WARDEN

Recover the Notice 10 designation from the palette *edit order* of two PCX
revisions, then unseal the clearance block with it.

Usage:
    python3 solve.py                 # downloads NOTICE10.ZIP if missing
    python3 solve.py NOTICE10.ZIP    # use an existing archive
"""
import io
import re
import sys
import zlib
import zipfile
import urllib.request

BASE = "http://ec2-44-244-248-243.us-west-2.compute.amazonaws.com:8107"
ZIP = "NOTICE10.ZIP"
TARGET_DESIG_CRC = 0x4F8A6DDF
TARGET_BLOCK_CRC = 0x59924A23
BLOCK = bytes.fromhex(
    "2F3E2E29372B64207431066C4103586F7162782A78756C36756748"
)


def load_archive(path):
    try:
        data = open(path, "rb").read()
    except FileNotFoundError:
        print(f"[*] downloading {BASE}/{ZIP}")
        data = urllib.request.urlopen(f"{BASE}/{ZIP}").read()
    return zipfile.ZipFile(io.BytesIO(data))


def ega_palette(blob):
    """16-colour VGA/EGA palette stored at header offset 16..63."""
    pal = blob[16:64]
    return [tuple(pal[i * 3:i * 3 + 3]) for i in range(16)]


def main():
    zf = load_archive(sys.argv[1] if len(sys.argv) > 1 else ZIP)
    pcx = ega_palette(zf.read("NOTICE10.PCX"))
    bak = ega_palette(zf.read("NOTICE10.BAK"))

    # BAK is the retained prior copy in numeric (standard EGA) order.
    # PCX holds the same entries in EDIT ORDER: most recently edited first.
    std_index = {c: i for i, c in enumerate(bak)}
    edit_order = [std_index[c] for c in pcx]  # output position -> station number
    print(f"[*] palette edit order (pos -> station): {edit_order}")

    # Read the notice against its table: paragraph row k, column = station.
    text = zf.read("NOTICE10.TXT").decode("latin-1")
    rows = [m.group(1) for m in
            (re.match(r"^\d{2} (.{16})", l) for l in text.splitlines()) if m]
    assert len(rows) == 16, len(rows)

    desig = "".join(rows[k][edit_order[k]] for k in range(16))
    crc = zlib.crc32(desig.encode()) & 0xFFFFFFFF
    print(f"[*] designation = {desig}  (CRC-32 {crc:08X})")
    assert crc == TARGET_DESIG_CRC, "designation seal check failed"

    # Unseal clearance: XOR block with designation repeated.
    clear = bytes(b ^ desig[i % len(desig)].encode()[0]
                  for i, b in enumerate(BLOCK))
    bcrc = zlib.crc32(clear) & 0xFFFFFFFF
    assert bcrc == TARGET_BLOCK_CRC, "clearance block seal check failed"

    print(f"[+] FLAG: {clear.decode()}")


if __name__ == "__main__":
    main()
