"""imageOTP - two-time-pad (keystream reuse) on two BMP images.

Both files are XORed with the SAME keystream, so
    C1 ^ C2 = (P1 ^ K) ^ (P2 ^ K) = P1 ^ P2
and the keystream cancels. The first 54 bytes of the XOR being all zero is itself the
proof of reuse (both plaintexts are BMPs with identical headers).

Sizes: 196662 = 54 (header) + 256*256*3 (24bpp pixels).

Outputs:
  xor_plain.bmp  - a valid 256x256 24bpp BMP containing the XOR of the two images
                   (the flag text is drawn in blue on flag.bmp, so it reads through)
  xor_plain.png  - same, converted for viewers that dislike BMP
  xor_gray.png   - per-channel contrast isolates: the red/green channels flip sign at
                   the flag's text pixels (flag text is pure blue), so their local
                   contrast outlines the text

Usage: python3 solve.py
"""

import struct

def bmp24_header(w, h):
    """54-byte BITMAPINFOHEADER-based header, bottom-up 24bpp."""
    row = ((w * 24 + 31) // 32) * 4
    px = row * h
    return (b"BM" + struct.pack("<IHHI", 54 + px, 0, 0, 54)
            + struct.pack("<IiiHHIIiiII", 40, w, h, 1, 24, 0, px, 2835, 2835, 0, 0))

c_flag = open("flag.bmp.enc", "rb").read()
c_tux = open("tux.bmp.enc", "rb").read()

print(f"[*] flag.bmp.enc: {len(c_flag)} bytes, tux.bmp.enc: {len(c_tux)} bytes")
assert len(c_flag) == len(c_tux), "different lengths -> not a plain keystream reuse"

x = bytes(p ^ q for p, q in zip(c_flag, c_tux))

hdr_zero = set(x[:54]) == {0}
print(f"[*] header XOR is all zero (proves identical plaintext headers => same key): {hdr_zero}")
print(f"[*] payload: {len(x) - 54} bytes = 256*256*3 -> {256 * 256 * 3}")
assert len(x) - 54 == 256 * 256 * 3

open("xor_plain.bmp", "wb").write(bmp24_header(256, 256) + x[54:])
open("xor_raw.bin", "wb").write(x)
print("[+] wrote xor_plain.bmp (256x256 24bpp) and xor_raw.bin")

# Convert to PNG for viewing/vision, and build a contrast-isolated channel image.
try:
    from PIL import Image, ImageChops, ImageOps

    img = Image.open("xor_plain.bmp")
    img.save("xor_plain.png")
    r, g, b = img.split()
    # The flag image is blue text on a white background.  For a background pixel the XOR
    # red/green are ~tux; for a text pixel they are tux itself -> the XOR of the red and
    # green channels highlights exactly the text region.
    r_edges = ImageOps.autocontrast(ImageChops.difference(r, Image.new("L", r.size, 255)))
    g_edges = ImageOps.autocontrast(ImageChops.difference(g, Image.new("L", g.size, 255)))
    ImageChops.lighter(r_edges, g_edges).save("xor_gray.png")
    ImageChops.lighter(ImageOps.autocontrast(r), ImageOps.autocontrast(g)).save("xor_rg.png")
    print("[+] wrote xor_plain.png, xor_gray.png, xor_rg.png")
except Exception as e:  # pragma: no cover
    print(f"[!] PIL step skipped: {type(e).__name__}: {e}")

print("[*] next: read the flag text from xor_plain.png (blue text over the Tux image)")
