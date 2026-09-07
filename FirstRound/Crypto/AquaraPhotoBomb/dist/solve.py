#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    APSARA PHOTOBOMB - CTF EXPLOIT                            ║
║                         Challenge by Cyrus (250 pts)                         ║
║                         Flag Format: MPTC{...}                               ║
╚══════════════════════════════════════════════════════════════════════════════╝

VULNERABILITY: AES-CTR Keystream Reuse (Many-Time Pad)
═══════════════════════════════════════════════════════════════════════════════

The challenge encrypts 8 tour photos using AES-CTR mode with per-band keys.
All images have the SAME total pixel count (307,200 pixels = 921,600 bytes)
but DIFFERENT dimensions.

CRITICAL FLAW: The same (key, counter_block) pair is reused for the same
band index across ALL images. Since band boundaries align by row number (not
byte offset), the keystream for each band is identical across images for
the overlapping region.

This creates a MANY-TIME PAD:
    C_i = P_i ⊕ KS    for all images i = 1..8

XORing ciphertexts cancels the keystream:
    C_i ⊕ C_j = P_i ⊕ P_j

With 8 images, we can recover plaintexts through:
  1. XOR analysis of ciphertext pairs
  2. Known-plaintext assumptions (black borders, sky, etc.)
  3. Crib-dragging for flag patterns (MPTC{...})
  4. Visual cryptography (flag distributed across images)

USAGE:
    Place all roll_*.enc files in the same directory and run:
    $ python3 solve.py
"""

from PIL import Image
from collections import Counter
import os

# ═══════════════════════════════════════════════════════════════════════════════
# CHALLENGE CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════

SHOTS = [
    ('roll_01.enc', 640, 480),
    ('roll_02.enc', 384, 800),
    ('roll_03.enc', 480, 640),
    ('roll_04.enc', 800, 384),
    ('roll_05.enc', 600, 512),
    ('roll_06.enc', 320, 960),
    ('roll_07.enc', 400, 768),
    ('roll_08.enc', 960, 320),
]

RAW_LEN = 921600      # 640*480*3 = all images have same pixel count
BAND_H = 56           # Horizontal band height in pixels
FLAG_FORMAT = "MPTC"  # Known flag format

# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def load_encrypted(path):
    """Load encrypted raw RGB data."""
    with open(path, 'rb') as f:
        data = f.read()
    if len(data) != RAW_LEN:
        print(f"[!] Warning: {path} has {len(data)} bytes, expected {RAW_LEN}")
    return data

def xor_bytes(*byte_strings):
    """XOR multiple byte strings together."""
    if not byte_strings:
        return b''
    result = bytearray(byte_strings[0])
    for bs in byte_strings[1:]:
        for i in range(min(len(result), len(bs))):
            result[i] ^= bs[i]
    return bytes(result)

def save_raw_as_png(raw_data, width, height, output_path):
    """Save raw RGB bytes as PNG image."""
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    img = Image.frombytes("RGB", (width, height), raw_data)
    img.save(output_path)
    print(f"  [PNG] {output_path}")

def is_mostly_printable(data, threshold=0.85):
    """Check if byte string is mostly printable ASCII."""
    if not data:
        return False
    printable = sum(1 for b in data if 32 <= b <= 126 or b in (9, 10, 13))
    return printable / len(data) >= threshold

def extract_band(data, band_idx, width, height):
    """Extract a horizontal band of pixels from raw RGB data."""
    band_pixel_h = BAND_H
    row_start = band_idx * band_pixel_h
    row_end = min(row_start + band_pixel_h, height)
    bytes_per_row = width * 3
    start = row_start * bytes_per_row
    end = row_end * bytes_per_row
    return data[start:end]

def find_flags_in_data(data):
    """Search for MPTC flag patterns and other common CTF flag formats."""
    patterns = [b'MPTC{', b'flag{', b'FLAG{', b'ctf{', b'CTF{', b'HTB{', b'picoCTF{']
    results = []
    for pat in patterns:
        pos = data.find(pat)
        while pos != -1:
            # Extract up to 100 bytes
            chunk = data[pos:pos+100]
            text = ''.join(chr(b) if 32 <= b <= 126 else '' for b in chunk)
            results.append((pos, text))
            pos = data.find(pat, pos + 1)
    return results

# ═══════════════════════════════════════════════════════════════════════════════
# ATTACK 1: XOR ALL CIPHERTEXTS (Visual Cryptography)
# ═══════════════════════════════════════════════════════════════════════════════

def attack_xor_all(ciphertexts, shots):
    """
    XOR all 8 ciphertexts together.
    If C_i = P_i ⊕ KS, then:
        C_1 ⊕ C_2 ⊕ ... ⊕ C_8 = P_1 ⊕ P_2 ⊕ ... ⊕ P_8

    If the flag is hidden across images (visual cryptography style),
    this might reveal it directly.
    """
    print("\n" + "━"*60)
    print("ATTACK 1: XOR All Ciphertexts")
    print("━"*60)

    out_dir = "output_01_xor_all"
    os.makedirs(out_dir, exist_ok=True)

    all_xor = bytes(RAW_LEN)
    for ct in ciphertexts:
        all_xor = xor_bytes(all_xor, ct)

    print(f"[*] Computed XOR of all {len(ciphertexts)} ciphertexts")

    # Save with each image's dimensions to see which reveals the flag
    for name, w, h in shots:
        out_path = os.path.join(out_dir, f"all_xor_{w}x{h}.png")
        save_raw_as_png(all_xor, w, h, out_path)

    # Search for flag text
    flags = find_flags_in_data(all_xor)
    if flags:
        print("\n[+] FLAG CANDIDATES FOUND:")
        for pos, text in flags:
            print(f"    Offset {pos}: {text}")
    else:
        print("[!] No flag patterns found in XORed data")

    return all_xor

# ═══════════════════════════════════════════════════════════════════════════════
# ATTACK 2: PAIRWISE XOR ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

def attack_pairwise_xor(ciphertexts, shots):
    """
    XOR every pair of ciphertexts: C_i ⊕ C_j = P_i ⊕ P_j
    Look for pairs that reveal structured data (indicating one is the flag).
    """
    print("\n" + "━"*60)
    print("ATTACK 2: Pairwise XOR Analysis")
    print("━"*60)

    out_dir = "output_02_pairwise_xor"
    os.makedirs(out_dir, exist_ok=True)

    print("[*] Generating all pairwise XOR combinations...")

    for i in range(len(ciphertexts)):
        for j in range(i+1, len(ciphertexts)):
            name_i, w_i, h_i = shots[i]
            name_j, w_j, h_j = shots[j]

            xored = xor_bytes(ciphertexts[i], ciphertexts[j])

            # Save with first image's dimensions
            out_path = os.path.join(out_dir, f"xor_{i+1:02d}_{j+1:02d}_{w_i}x{h_i}.png")
            save_raw_as_png(xored, w_i, h_i, out_path)

            # Check for flag patterns
            flags = find_flags_in_data(xored)
            if flags:
                print(f"\n[+] FLAGS in roll_{i+1:02d} ⊕ roll_{j+1:02d}:")
                for pos, text in flags:
                    print(f"    Offset {pos}: {text}")

# ═══════════════════════════════════════════════════════════════════════════════
# ATTACK 3: BAND-ALIGNED RECOVERY
# ═══════════════════════════════════════════════════════════════════════════════

def attack_band_aligned(ciphertexts, shots):
    """
    Since encryption uses per-band keys, bands align by row index.
    For each band position, XOR across all images to cancel keystream.

    Band 0 = rows 0-55 for ALL images (same keystream)
    Band 1 = rows 56-111 for ALL images (same keystream)
    etc.
    """
    print("\n" + "━"*60)
    print("ATTACK 3: Band-Aligned Recovery")
    print("━"*60)

    out_dir = "output_03_band_aligned"
    os.makedirs(out_dir, exist_ok=True)

    # Maximum number of bands (for tallest image: 960 height)
    max_bands = (960 + BAND_H - 1) // BAND_H  # 18 bands

    for img_idx, (name, w, h) in enumerate(shots):
        print(f"\n[*] Processing {name} ({w}x{h})...")

        recovered = bytearray(RAW_LEN)
        num_bands = (h + BAND_H - 1) // BAND_H

        for band_idx in range(num_bands):
            # Extract this band from current image
            band_data = extract_band(ciphertexts[img_idx], band_idx, w, h)

            # XOR with same band from ALL other images
            # (only overlapping bytes - first min_band_size bytes)
            band_xor = bytearray(band_data)

            for other_idx, (_, w2, h2) in enumerate(shots):
                if other_idx != img_idx:
                    other_band = extract_band(ciphertexts[other_idx], band_idx, w2, h2)
                    # Only XOR overlapping region
                    overlap = min(len(band_xor), len(other_band))
                    for k in range(overlap):
                        band_xor[k] ^= other_band[k]

            # Place recovered band back
            row_start = band_idx * BAND_H
            bytes_per_row = w * 3
            start = row_start * bytes_per_row
            end = start + len(band_xor)
            recovered[start:end] = band_xor

        out_path = os.path.join(out_dir, f"band_recovered_{name.replace('.enc', '.png')}")
        save_raw_as_png(bytes(recovered), w, h, out_path)

# ═══════════════════════════════════════════════════════════════════════════════
# ATTACK 4: STATISTICAL ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

def attack_statistical(ciphertexts, shots):
    """
    Statistical approach: If multiple images have similar content (e.g., sky,
    stone, vegetation from Angkor temples), XORing many ciphertexts might
    reveal the outlier (the image with the hidden message).
    """
    print("\n" + "━"*60)
    print("ATTACK 4: Statistical Analysis")
    print("━"*60)

    # Count byte value frequencies at each position
    print("[*] Analyzing byte distributions...")

    # Find positions where all ciphertexts agree
    agreements = []
    for pos in range(RAW_LEN):
        bytes_at_pos = [ct[pos] for ct in ciphertexts]
        most_common = Counter(bytes_at_pos).most_common(1)[0]
        agreements.append(most_common[1])

    all_8 = sum(1 for a in agreements if a == 8)
    at_least_7 = sum(1 for a in agreements if a >= 7)
    at_least_6 = sum(1 for a in agreements if a >= 6)

    print(f"  All 8 agree:      {all_8:6d} bytes ({all_8/RAW_LEN*100:.2f}%)")
    print(f"  At least 7 agree: {at_least_7:6d} bytes ({at_least_7/RAW_LEN*100:.2f}%)")
    print(f"  At least 6 agree: {at_least_6:6d} bytes ({at_least_6/RAW_LEN*100:.2f}%)")

    # High agreement suggests common plaintext (e.g., all photos have similar sky)
    # Low agreement suggests varying content (possibly the hidden message)

# ═══════════════════════════════════════════════════════════════════════════════
# ATTACK 5: CRIB DRAGGING (MPTC FLAG FORMAT)
# ═══════════════════════════════════════════════════════════════════════════════

def attack_crib_drag(ciphertexts, shots):
    """
    Try known plaintext cribs to recover keystream and decrypt.
    Primary target: MPTC{...} flag format.
    """
    print("\n" + "━"*60)
    print("ATTACK 5: Crib Dragging (Target: MPTC{...})")
    print("━"*60)

    cribs = [
        (b'MPTC{', "MPTC flag"),
        (b'flag{', "flag"),
        (b'FLAG{', "FLAG"),
        (b'\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00', "black"),
        (b'\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff\xff', "white"),
    ]

    print("[*] Sliding cribs across ciphertext pairs...")
    found = []

    for i in range(len(ciphertexts)):
        for j in range(i+1, len(ciphertexts)):
            xored = xor_bytes(ciphertexts[i], ciphertexts[j])

            for crib, label in cribs:
                for pos in range(len(xored) - len(crib) + 1):
                    decrypted = xor_bytes(xored[pos:pos+len(crib)], crib)

                    if is_mostly_printable(decrypted):
                        text = ''.join(chr(b) if 32 <= b <= 126 else '?' for b in decrypted)
                        if '{' in text or '}' in text or 'MPTC' in text:
                            found.append((i+1, j+1, pos, label, text))
                            print(f"  [CRIB] roll_{i+1:02d}⊕roll_{j+1:02d} @ {pos} ({label}): {text}")

    if not found:
        print("  No flags found with basic cribs.")

    return found

# ═══════════════════════════════════════════════════════════════════════════════
# ATTACK 6: ASSUME ONE IMAGE IS THE KEYSTREAM
# ═══════════════════════════════════════════════════════════════════════════════

def attack_keystream_recovery(ciphertexts, shots):
    """
    If one image is known to be all-black or all-white, its ciphertext
    IS the keystream. Try assuming each image is the keystream and decrypt
    the others.

    In CTFs, sometimes one "image" is actually just the keystream stored
    as if it were an image.
    """
    print("\n" + "━"*60)
    print("ATTACK 6: Keystream Recovery (Assumption Testing)")
    print("━"*60)

    out_dir = "output_06_keystream"
    os.makedirs(out_dir, exist_ok=True)

    print("[*] Assuming each image is the keystream and decrypting others...")

    for ks_idx, (ks_name, ks_w, ks_h) in enumerate(shots):
        ks = ciphertexts[ks_idx]  # Assume this IS the keystream

        sub_dir = os.path.join(out_dir, f"ks_from_roll_{ks_idx+1:02d}")
        os.makedirs(sub_dir, exist_ok=True)

        for dec_idx, (dec_name, dec_w, dec_h) in enumerate(shots):
            if dec_idx == ks_idx:
                continue

            # Decrypt: P = C ⊕ KS
            decrypted = xor_bytes(ciphertexts[dec_idx], ks)

            out_path = os.path.join(sub_dir, f"decrypted_roll_{dec_idx+1:02d}_{dec_w}x{dec_h}.png")
            save_raw_as_png(decrypted, dec_w, dec_h, out_path)

            # Check for MPTC flag
            flags = find_flags_in_data(decrypted)
            if flags:
                print(f"\n[+] FLAGS found with KS from roll_{ks_idx+1:02d}:")
                for pos, text in flags:
                    print(f"    Offset {pos}: {text}")

        print(f"  Tested keystream from {ks_name}")

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    print("╔" + "═"*66 + "╗")
    print("║" + " APSARA PHOTOBOMB - CTF EXPLOIT ".center(66) + "║")
    print("║" + " Challenge by Cyrus (250 pts) ".center(66) + "║")
    print("║" + " Flag Format: MPTC{...} ".center(66) + "║")
    print("╚" + "═"*66 + "╝")

    # Load encrypted files
    print("\n[*] Loading encrypted photo frames...")
    ciphertexts = []
    for name, w, h in SHOTS:
        if os.path.exists(name):
            ct = load_encrypted(name)
            ciphertexts.append(ct)
            print(f"  [OK] {name}: {len(ct)} bytes ({w}×{h})")
        else:
            print(f"  [MISSING] {name}: File not found!")
            print("\n[!] Please ensure all roll_*.enc files are in the current directory.")
            return

    print(f"\n[+] Loaded {len(ciphertexts)}/8 encrypted frames")

    # Run all attacks
    attack_xor_all(ciphertexts, SHOTS)
    attack_pairwise_xor(ciphertexts, SHOTS)
    attack_band_aligned(ciphertexts, SHOTS)
    attack_statistical(ciphertexts, SHOTS)
    attack_crib_drag(ciphertexts, SHOTS)
    attack_keystream_recovery(ciphertexts, SHOTS)

    print("\n" + "═"*66)
    print("EXPLOIT COMPLETE")
    print("═"*66)
    print("""
Check the output directories for recovered images:
  • output_01_xor_all/       - XOR of all ciphertexts
  • output_02_pairwise_xor/    - All pairwise XOR combinations  
  • output_03_band_aligned/    - Band-aligned recovery
  • output_06_keystream/       - Keystream assumption tests

The MPTC flag should be visible in one of the recovered PNG images.
Look for readable text or a recognizable flag format.
""")

if __name__ == "__main__":
    main()