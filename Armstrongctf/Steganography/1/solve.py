#!/usr/bin/env python3
"""Extract the ZIP payload appended after Chimera Gate's PNG IEND chunk."""

import argparse
import io
import re
import zipfile
from pathlib import Path


IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"
FLAG_RE = re.compile(rb"AJCCBC\{[^}]+\}")


def recover(bundle_path: Path) -> tuple[str, int, list[str]]:
    with zipfile.ZipFile(bundle_path) as outer:
        image_name = next(name for name in outer.namelist() if name.lower().endswith(".png"))
        image = outer.read(image_name)

    png_end = image.index(IEND) + len(IEND)
    if image[png_end : png_end + 4] != b"PK\x03\x04":
        raise ValueError("no ZIP local header directly after the PNG IEND chunk")

    with zipfile.ZipFile(io.BytesIO(image)) as trailer:
        members = trailer.namelist()
        report = trailer.read("exfil_report.txt")
    flag = FLAG_RE.search(report)
    if not flag:
        raise ValueError("containment token missing from embedded report")
    return flag.group().decode(), png_end, members


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "bundle",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("chimera-gate.zip"),
    )
    args = parser.parse_args()
    flag, png_end, members = recover(args.bundle)
    print(f"[+] PNG IEND ends at offset {png_end}; ZIP local header follows immediately")
    print(f"[+] Appended ZIP members: {', '.join(members)}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
