#!/usr/bin/env python3
"""Organizer-only build script for 'The Human Firewall'.

Generates:
  - a distorted CAPTCHA PNG (the thing only a human is meant to read)
  - build/embedded_data.h -- the C header with everything the binary needs
    baked in (encrypted PNG, encrypted flag, comparison hash, LCG seed)

Run:
    FLAG='KTORM{...}' python3 build/gen_captcha.py
Then compile with build/compile.sh.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))

FLAG = os.environ.get("FLAG") or "KTORM{Y0U_4R3_D3F1N1T3LY_HUM4N}"

# Characters that render unambiguously at small size in most fonts.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789"
CAPTCHA_TEXT = "kR7mXpQ4"  # fixed for reproducible builds; change freely

SEED = 0xA53C91F7  # LCG seed used (as-is) when no debugger is attached
FNV_OFFSET_A = 0xCBF29CE484222325  # key for flag XOR (never stored in binary)
FNV_OFFSET_B = 0x84222325CBF29CE4  # key for the stored comparison hash
FNV_PRIME = 0x100000001B3
MASK64 = (1 << 64) - 1


def fnv1a(data: bytes, offset_basis: int) -> int:
    h = offset_basis
    for b in data:
        h ^= b
        h = (h * FNV_PRIME) & MASK64
    return h


def double_fnv(data: bytes, basis: int) -> bytes:
    """128-bit output: two independent 64-bit FNV-1a passes."""
    h1 = fnv1a(data, basis)
    h2 = fnv1a(data[::-1] + b"\x00", basis ^ 0x2545F4914F6CDD1D)
    return h1.to_bytes(8, "little") + h2.to_bytes(8, "little")


def lcg_key(seed: int, length: int = 16) -> bytes:
    state = seed & 0xFFFFFFFF
    out = bytearray()
    for _ in range(length):
        state = (state * 1103515245 + 12345) & 0xFFFFFFFF
        out.append((state >> 13) & 0xFF)
    return bytes(out)


def xor_repeat(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def render_captcha(text: str) -> bytes:
    W, H = 260, 90
    img = Image.new("RGB", (W, H), (238, 232, 214))
    draw = ImageDraw.Draw(img)

    rng = random.Random(1337)

    # background clutter: random short strokes and dots
    for _ in range(18):
        x0, y0 = rng.randint(0, W), rng.randint(0, H)
        x1, y1 = x0 + rng.randint(-20, 20), y0 + rng.randint(-20, 20)
        draw.line([(x0, y0), (x1, y1)], fill=tuple(rng.randint(170, 215) for _ in range(3)), width=1)
    for _ in range(60):
        x, y = rng.randint(0, W), rng.randint(0, H)
        draw.point((x, y), fill=tuple(rng.randint(150, 210) for _ in range(3)))

    font = None
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(candidate):
            font = ImageFont.truetype(candidate, 40)
            break
    if font is None:
        font = ImageFont.load_default()

    x = 15
    for ch in text:
        glyph = Image.new("RGBA", (50, 60), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(glyph)
        gdraw.text((8, 5), ch, font=font, fill=(20, 20, 60, 255))
        angle = rng.uniform(-20, 20)
        glyph = glyph.rotate(angle, resample=Image.BICUBIC, expand=True)
        y = rng.randint(12, 26)
        img.paste(glyph, (x, y), glyph)
        x += rng.randint(27, 33)

    # foreground noise: a couple of thin wavy strike-through lines
    for _ in range(2):
        pts = []
        yb = rng.randint(25, H - 25)
        for xx in range(0, W, 8):
            pts.append((xx, yb + int(8 * __import__("math").sin(xx / 14.0 + rng.random() * 4))))
        draw.line(pts, fill=tuple(rng.randint(140, 190) for _ in range(3)), width=1)

    img = img.filter(ImageFilter.SMOOTH)

    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def c_bytes(name: str, data: bytes) -> str:
    body = ", ".join(str(b) for b in data)
    return f"static const unsigned char {name}[{len(data)}] = {{ {body} }};\nstatic const unsigned int {name}_len = {len(data)};\n"


MASK64 = (1 << 64) - 1


def rotl64(x: int, r: int) -> int:
    x &= MASK64
    return ((x << r) | (x >> (64 - r))) & MASK64


# The license-key gate: argv[1] must be a 16-hex-digit number X such that
# ((((X + C1) ^ C2) * C3 mod 2**64) rotl R) ^ C4 == TARGET.
# Reversing this chain (recovering C1..C4, R, TARGET from the disassembly,
# then algebraically inverting each step) is the actual "hard reverse
# engineering" gate. X's low 32 bits become the LCG seed for the real
# captcha image, so guessing wrong (or skipping straight to a debugger)
# either refuses outright or silently produces a garbage image.
C1 = 0x243F6A8885A308D3
C2 = 0x13198A2E03707344
C3 = 0xA24BAED4963EE407  # must be odd (invertible mod 2**64)
ROT_R = 29
C4 = 0x452821E638D01377

# SECRET_X's low 32 bits MUST equal SEED so the rest of the pipeline
# (image key derivation) lines up with what was used to encrypt PNG_ENC.
SECRET_X = 0xDEADBEEF00000000 | SEED
assert C3 & 1 == 1


def license_target(x: int) -> int:
    t1 = (x + C1) & MASK64
    t2 = t1 ^ C2
    t3 = (t2 * C3) & MASK64
    t4 = rotl64(t3, ROT_R)
    return t4 ^ C4


def main():
    png_bytes = render_captcha(CAPTCHA_TEXT)
    key1 = lcg_key(SEED)
    png_enc = xor_repeat(png_bytes, key1)

    expected_hash = double_fnv(CAPTCHA_TEXT.encode(), FNV_OFFSET_B)  # stored in binary, one-way
    # flag_enc is XORed with double_fnv(text, FNV_OFFSET_A) -- a DIFFERENT
    # one-way function of the same secret. Knowing expected_hash does not
    # give you this key; you have to actually know CAPTCHA_TEXT.
    key2 = double_fnv(CAPTCHA_TEXT.encode(), FNV_OFFSET_A)
    flag_enc = xor_repeat(FLAG.encode(), key2)

    target = license_target(SECRET_X)

    header = os.path.join(HERE, "embedded_data.h")
    with open(header, "w") as f:
        f.write("// AUTO-GENERATED by build/gen_captcha.py -- do not edit by hand.\n")
        f.write(f"#define LICENSE_C1 0x{C1:016X}ULL\n")
        f.write(f"#define LICENSE_C2 0x{C2:016X}ULL\n")
        f.write(f"#define LICENSE_C3 0x{C3:016X}ULL\n")
        f.write(f"#define LICENSE_ROT_R {ROT_R}\n")
        f.write(f"#define LICENSE_C4 0x{C4:016X}ULL\n")
        f.write(f"#define LICENSE_TARGET 0x{target:016X}ULL\n")
        f.write(f"#define FNV_OFFSET_A 0x{FNV_OFFSET_A:016X}ULL\n")
        f.write(f"#define FNV_OFFSET_B 0x{FNV_OFFSET_B:016X}ULL\n")
        f.write(c_bytes("PNG_ENC", png_enc))
        f.write(c_bytes("FLAG_ENC", flag_enc))
        f.write(c_bytes("EXPECTED_HASH", expected_hash))

    print("[+] wrote", header)
    print("[+] CAPTCHA_TEXT (ground truth, keep out of the handout):", CAPTCHA_TEXT)
    print("[+] SECRET_X (the correct license key, 16 hex digits):", f"{SECRET_X:016X}")
    print("[+] FLAG:", FLAG)


if __name__ == "__main__":
    main()
