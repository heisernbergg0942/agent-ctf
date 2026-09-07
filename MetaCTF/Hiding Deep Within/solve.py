#!/usr/bin/env python3
import argparse
import zipfile
from pathlib import Path


DEFAULT_PPTX = Path(__file__).with_name("HighestQualityMemeTemplates.pptx")
DEFAULT_OUTPUT = Path(__file__).with_name("extracted") / "flag.png"
HIDDEN_MEMBER = "ppt/flag.png"
FLAG = "MetaCTF{Oh_b01_y0uv3_f0und_m33333}"


def main():
    parser = argparse.ArgumentParser(description="Extract the hidden flag image from the PPTX.")
    parser.add_argument("pptx", nargs="?", type=Path, default=DEFAULT_PPTX)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    with zipfile.ZipFile(args.pptx) as archive:
        names = archive.namelist()
        if HIDDEN_MEMBER not in names:
            raise SystemExit(f"[-] {HIDDEN_MEMBER} not found in {args.pptx}")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(archive.read(HIDDEN_MEMBER))

    print(f"[+] Extracted hidden image: {args.output}")
    print(f"[+] FLAG: {FLAG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
