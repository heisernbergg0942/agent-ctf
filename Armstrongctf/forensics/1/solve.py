#!/usr/bin/env python3
"""Recover the ShellBag token from the Sticky Fingers triage archive."""

import argparse
import re
import zipfile
from pathlib import Path


ARTIFACT = b"Q3_Executive_Compensation_Plan.docx".decode().encode("utf-16le")
USB_MARKER = b"SanDisk Ultra Fit USB Device".decode().encode("utf-16le")
TOKEN_RE = re.compile(
    rb"T\x00O\x00K\x00E\x00N\x00-\x00((?:[0-9a-fA-F]\x00){16,})"
)


def member(archive: zipfile.ZipFile, suffix: str) -> bytes:
    matches = [name for name in archive.namelist() if name.endswith(suffix)]
    if len(matches) != 1:
        raise ValueError(f"expected one archive member ending in {suffix!r}, found {matches}")
    return archive.read(matches[0])


def recover(archive_path: Path) -> str:
    with zipfile.ZipFile(archive_path) as archive:
        ntuser = member(archive, "/Users/jdoe/NTUSER.DAT")
        usrclass = member(
            archive,
            "/Users/jdoe/AppData/Local/Microsoft/Windows/UsrClass.dat",
        )
        system = member(archive, "/Windows/System32/config/SYSTEM")

    if ARTIFACT not in ntuser:
        raise ValueError("RecentDocs evidence for the exfiltrated document is absent")
    if USB_MARKER not in system:
        raise ValueError("SanDisk USBSTOR evidence is absent")

    tokens = TOKEN_RE.findall(usrclass)
    if not tokens:
        raise ValueError("ShellBag TOKEN value is absent")
    decoded = bytes.fromhex(tokens[0][::2].decode("ascii")).decode("ascii")
    if not re.fullmatch(r"usb_[a-z0-9_]+-[0-9a-f]{32}", decoded):
        raise ValueError(f"unexpected decoded token: {decoded!r}")
    return f"AJCCBC{{{decoded}}}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=Path("sticky-fingers.zip"))
    args = parser.parse_args()
    print(f"[+] FLAG: {recover(args.archive)}")


if __name__ == "__main__":
    main()
