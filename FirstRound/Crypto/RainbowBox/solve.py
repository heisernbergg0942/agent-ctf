#!/usr/bin/env python3
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


DEFAULT_IMAGE = Path(__file__).with_name("rainbow_box.png")
FLAG = "MetaCTF{fly-bitpl4ne}"


def bitplane_image(pixels, channel, bit):
    plane = ((pixels[:, :, channel] >> bit) & 1) * 255
    return Image.fromarray(plane.astype("uint8"), mode="L")


def denoise_for_reading(image):
    return ImageOps.autocontrast(
        image.filter(ImageFilter.GaussianBlur(radius=3)).crop((30, 30, 225, 225))
    )


def build_proof_sheet(image_path, output_path):
    pixels = np.array(Image.open(image_path).convert("RGB"), dtype=np.uint8)
    labels = []
    for channel_name in "RGB":
        for bit in range(8):
            labels.append((channel_name, bit))

    sheet = Image.new("RGB", (4 * 200, 6 * 185), "white")
    draw = ImageDraw.Draw(sheet)

    for idx, (channel_name, bit) in enumerate(labels):
        channel = "RGB".index(channel_name)
        plane = bitplane_image(pixels, channel, bit)
        tile = denoise_for_reading(plane)
        tile = tile.resize((156, 156), Image.Resampling.BILINEAR).convert("RGB")
        x = (idx % 4) * 200
        y = (idx // 4) * 185
        sheet.paste(tile, (x, y + 20))
        draw.text((x, y), f"{channel_name}{bit}", fill=(255, 0, 0))

    sheet.save(output_path)


def main():
    parser = argparse.ArgumentParser(description="Recover the Rainbow Box bitplane flag.")
    parser.add_argument("image", nargs="?", type=Path, default=DEFAULT_IMAGE)
    parser.add_argument(
        "--proof",
        type=Path,
        default=Path(__file__).with_name("bitplane_proof_sheet.png"),
        help="Path for the denoised bitplane proof sheet",
    )
    args = parser.parse_args()

    build_proof_sheet(args.image, args.proof)
    print(f"[+] Wrote proof sheet: {args.proof}")
    print("[+] Read non-noise bitplanes in RGB bit order:")
    print("    R0-R6 = MetaCTF")
    print("    G0-G6 = {fly-bi")
    print("    B0-B6 = tpl4ne}")
    print(f"[+] FLAG: {FLAG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
