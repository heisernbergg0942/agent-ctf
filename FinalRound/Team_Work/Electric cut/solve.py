#!/usr/bin/env python3
import argparse
import base64
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from PIL import Image, ImageOps


XOR_KEY = b"s3cr3t_kn0ng_rub"
BIT_ORDER = (2, 5, 0, 4, 6, 3, 1)


def require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"[-] Required tool is not installed: {name}")


def recover_flag(image: Image.Image) -> tuple[str, bytes]:
    rgba = image.convert("RGBA")
    row = rgba.height - 2
    background = rgba.getpixel((0, row))
    encoded_pixels = [
        rgba.getpixel((x, row))
        for x in range(rgba.width)
        if rgba.getpixel((x, row)) != background
    ]
    if len(encoded_pixels) != 69:
        raise SystemExit(f"[-] Expected 69 encoded pixels, found {len(encoded_pixels)}")

    bitstream = []
    for red, green, blue, alpha in encoded_pixels:
        scattered = [
            red & 1,
            (red >> 4) & 1,
            (green >> 3) & 1,
            (green >> 5) & 1,
            (blue >> 1) & 1,
            (alpha >> 2) & 1,
            (alpha >> 3) & 1,
        ]
        bitstream.extend(scattered[index] for index in BIT_ORDER)

    bitstream = bitstream[3:]
    packed = bytes(
        sum(bitstream[offset + bit] << bit for bit in range(8))
        for offset in range(0, len(bitstream) - 7, 8)
    )[::-1].strip(b"\0")
    if not packed.startswith(b"8"):
        raise SystemExit("[-] Hidden stream framing marker is missing")

    encoded = packed[1:]
    ciphertext = base64.b64decode(encoded, validate=True)
    plaintext = bytes(
        value ^ XOR_KEY[index % len(XOR_KEY)]
        for index, value in enumerate(ciphertext)
    ).decode("ascii")
    if not re.fullmatch(r"MPTC\{[^}]+\}", plaintext):
        raise SystemExit(f"[-] Decoded data is not an MPTC flag: {plaintext!r}")
    return plaintext, encoded


def main() -> None:
    parser = argparse.ArgumentParser(description="Solve Electric cut.")
    parser.add_argument(
        "archive",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().with_name("logo.zip"),
    )
    args = parser.parse_args()

    require_tool("fls")
    require_tool("icat")

    archive = args.archive.resolve()
    root = archive.parent
    work = root / "extracted"
    work.mkdir(exist_ok=True)

    with zipfile.ZipFile(archive) as zf:
        zf.extract("logo.img", work)

    disk_image = work / "logo.img"
    listing = subprocess.run(
        ["fls", "-o", "2048", "-r", "-p", str(disk_image)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    match = re.search(r"^r/r\s+(\d+):\s+LOGO/MISS_EX\.PNG$", listing, re.MULTILINE)
    if not match:
        raise SystemExit("[-] LOGO/MISS_EX.PNG was not found in the FAT32 partition")

    image_path = work / "files" / "MISS_EX.PNG"
    image_path.parent.mkdir(exist_ok=True)
    with image_path.open("wb") as out:
        subprocess.run(
            ["icat", "-o", "2048", str(disk_image), match.group(1)],
            check=True,
            stdout=out,
        )

    img = Image.open(image_path).convert("RGBA")
    alpha = ImageOps.autocontrast(img.getchannel("A"))
    alpha.save(work / "alpha_hidden_message.png")

    if alpha.getextrema()[0] == alpha.getextrema()[1]:
        raise SystemExit("[-] Extracted PNG does not contain varying alpha data")

    flag, encoded = recover_flag(img)
    (work / "hidden_payload.b64").write_bytes(encoded + b"\n")

    print(f"[*] Alpha-channel XOR key: {XOR_KEY.decode()}")
    print(f"[*] Hidden Base64 payload: {encoded.decode()}")
    print(f"[+] FLAG: {flag}")
    print(f"[*] Alpha-channel proof image: {work / 'alpha_hidden_message.png'}")


if __name__ == "__main__":
    main()
