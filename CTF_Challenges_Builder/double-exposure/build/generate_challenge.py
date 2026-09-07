#!/usr/bin/env python3
"""Organizer-only build script for 'Double Exposure' (Crypto, nonce reuse /
two-time pad in AES-CTR).

Story: a temple photographer's camera reused the same AES-CTR
key+nonce for two rolls of film. One roll (a plain test shot) survived
unencrypted on a separate backup. The other roll -- the one with the
flag written across it -- did not.

Run:
    FLAG='KTORM{...}' python3 build/generate_challenge.py
"""
import hashlib
import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HANDOUT = os.path.join(ROOT, "dist", "handout")

FLAG = os.environ.get("FLAG") or "KTORM{tw0_t1m3_p4d_n3v3r_reu53_a_n0nc3}"

# Fixed for reproducible builds -- change freely, both roles derive from it.
AES_KEY = hashlib.sha256(b"apsara-darkroom-2026").digest()  # 32 bytes -> AES-256
NONCE = b"\x00" * 16  # the actual bug: identical nonce reused for both rolls

W, H = 480, 320


def _font(size):
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(candidate):
            return __import__("PIL.ImageFont", fromlist=["ImageFont"]).truetype(candidate, size)
    return __import__("PIL.ImageFont", fromlist=["ImageFont"]).load_default()


def render_ppm(draw_fn, footer: bytes = b"") -> bytes:
    """Render an RGB image with the given draw callback, return raw PPM
    (P6) bytes -- uncompressed, unfiltered, so ciphertext XOR arithmetic
    lines up byte-for-byte with pixel data. (PNG's per-scanline filtering
    and zlib compression would break that.) An optional trailing footer
    (also encrypted, since it's appended before encryption) makes the
    flag reliably machine-extractable in addition to visible in the image."""
    img = Image.new("RGB", (W, H), (216, 185, 138))  # sandstone
    draw = ImageDraw.Draw(img)
    draw_fn(img, draw)
    header = f"P6\n{W} {H}\n255\n".encode()
    return header + img.tobytes() + footer


def draw_reference(img, draw):
    draw.rectangle([0, 0, W, H], fill=(216, 185, 138))
    draw.ellipse([W // 2 - 70, H // 2 - 90, W // 2 + 70, H // 2 + 90], fill=(110, 20, 35))
    draw.text((20, 20), "Camera test shot -- roll B", font=_font(18), fill=(40, 24, 12))
    draw.text((20, H - 40), "unmodified backup copy", font=_font(14), fill=(70, 50, 30))


def draw_secret(img, draw):
    draw.rectangle([0, 0, W, H], fill=(216, 185, 138))
    draw.polygon(
        [(W // 2, 40), (W // 2 - 60, H - 60), (W // 2 + 60, H - 60)],
        fill=(74, 46, 24),
    )
    draw.text((20, 20), "Roll A -- temple archive scan", font=_font(18), fill=(40, 24, 12))
    draw.text((14, H // 2 - 8), FLAG, font=_font(13), fill=(212, 175, 55))


def aes_ctr_encrypt(plaintext: bytes, key: bytes, nonce: bytes) -> bytes:
    encryptor = Cipher(algorithms.AES(key), modes.CTR(nonce)).encryptor()
    return encryptor.update(plaintext) + encryptor.finalize()


def main():
    os.makedirs(HANDOUT, exist_ok=True)

    footer_a = f"\n# {FLAG}\n".encode()
    footer_b = (b"\n# no secret here, just a reference frame" + b" " * 64)[: len(footer_a)]

    plaintext_b = render_ppm(draw_reference, footer=footer_b)
    plaintext_a = render_ppm(draw_secret, footer=footer_a)
    assert len(plaintext_a) == len(plaintext_b), "images must be identical length for CTR alignment"

    ciphertext_a = aes_ctr_encrypt(plaintext_a, AES_KEY, NONCE)
    ciphertext_b = aes_ctr_encrypt(plaintext_b, AES_KEY, NONCE)

    with open(os.path.join(HANDOUT, "roll_a.enc"), "wb") as f:
        f.write(ciphertext_a)
    with open(os.path.join(HANDOUT, "roll_b.enc"), "wb") as f:
        f.write(ciphertext_b)
    with open(os.path.join(HANDOUT, "roll_b_backup.ppm"), "wb") as f:
        f.write(plaintext_b)

    print("[+] handout written to", HANDOUT)
    print("[+] FLAG:", FLAG)


if __name__ == "__main__":
    main()
