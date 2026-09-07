#!/usr/bin/env python3
"""
Ghost Command Level 2 - full static solve chain.

1. Extract the outer PowerShell Base64 blob from ghost_command.ps1
2. Decode + XOR with key "khmaoch_cute" -> layer2.ps1
3. From layer2.ps1, extract $pink_grave and $ghost_payload
4. Decode + XOR $ghost_payload -> PyInstaller EXE
5. Extract Python bytecode ('ghost' entry) from the EXE
6. Disassemble / marshal-load the bytecode to find __recover_pink_grave
7. Apply the real decryption to $pink_grave -> ghost_cr.mp4

No binaries are executed; everything is done statically with Python.
"""

import base64
import marshal
import os
import re
import shutil
import zipfile

from PyInstaller.archive.readers import CArchiveReader

CHALLENGE_DIR = os.path.dirname(os.path.abspath(__file__))
ZIP_PATH = os.path.join(CHALLENGE_DIR, "ghost_command_level2.zip")
OUT_DIR = os.path.join(CHALLENGE_DIR, "extracted")
KEY = "khmaoch_cute"


def ensure_clean_outdir():
    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(OUT_DIR)


def extract_zip():
    with zipfile.ZipFile(ZIP_PATH, "r") as z:
        z.extractall(OUT_DIR)
    print("[+] Extracted challenge zip")


def decrypt_layer1():
    ps1_path = os.path.join(OUT_DIR, "ghost_command.ps1")
    with open(ps1_path, "r", encoding="utf-8", errors="ignore") as f:
        ps = f.read()

    m = re.search(r"\$fog=@'\s*\n(.*?)\n'@", ps, re.DOTALL)
    if not m:
        raise ValueError("[-] Could not extract $fog blob")

    b64 = re.sub(r"\s", "", m.group(1))
    raw = base64.b64decode(b64)
    out = bytearray(b ^ ord(KEY[i % len(KEY)]) for i, b in enumerate(raw))

    layer2_path = os.path.join(OUT_DIR, "layer2.ps1")
    with open(layer2_path, "wb") as f:
        f.write(bytes(out))
    print(f"[+] Layer 1 decrypted -> {layer2_path} ({len(out)} bytes)")
    return layer2_path


def extract_payloads(layer2_path):
    with open(layer2_path, "rb") as f:
        data = f.read().decode("utf-8", errors="ignore")

    # pink_grave blob
    m = re.search(r"\$pink_grave = @'\s*\n(.*?)\n'@", data, re.DOTALL)
    pink_b64 = re.sub(r"\s", "", m.group(1))
    print(f"[+] pink_grave b64 length: {len(pink_b64)}")

    # ghost_payload blob
    m2 = re.search(r"\$ghost_payload = @'\s*\n(.*?)\n# ghost_payload_end", data, re.DOTALL)
    ghost_b64 = re.sub(r"\s", "", m2.group(1))
    print(f"[+] ghost_payload b64 length: {len(ghost_b64)}")

    ghost_bytes = base64.b64decode(ghost_b64)
    exe = bytearray(b ^ ord(KEY[i % len(KEY)]) for i, b in enumerate(ghost_bytes))

    exe_path = os.path.join(OUT_DIR, "ghost_payload.exe")
    with open(exe_path, "wb") as f:
        f.write(bytes(exe))
    print(f"[+] ghost_payload.exe saved ({len(exe)} bytes)")

    return pink_b64, exe_path


def extract_python_bytecode(exe_path):
    archive = CArchiveReader(exe_path)
    pyc_data = archive.extract("ghost")
    pyc_path = os.path.join(OUT_DIR, "ghost.pyc")
    with open(pyc_path, "wb") as f:
        f.write(pyc_data)
    print(f"[+] Extracted ghost.pyc ({len(pyc_data)} bytes)")
    return pyc_path


def analyze_bytecode(pyc_path):
    with open(pyc_path, "rb") as f:
        data = f.read()

    # Python 3.13 pyc: marshal data starts at offset 0 in the embedded entry
    code = marshal.loads(data)
    print(f"[+] Loaded code object: {code.co_name}")

    # Print constants to confirm keys / message / decoy
    print("[+] Top-level constants:")
    for const in code.co_consts:
        if isinstance(const, type(code)):
            print(f"    code: {const.co_name}")
        else:
            s = repr(const)
            if len(s) > 80:
                s = s[:80] + "..."
            print(f"    const: {s}")

    return code


def decrypt_pink_grave(pink_b64):
    data = base64.b64decode(pink_b64)
    __k = bytes([107, 104, 109, 97, 111, 99, 104, 95, 99, 117, 116, 101])
    __s = bytes([112, 105, 110, 107, 95, 103, 114, 97, 118, 101])

    out = bytearray()
    for i, v in enumerate(data):
        out.append(v ^ __k[i % 12] ^ __s[i % 10] ^ ((i * 17 + 3) & 255))

    recovered = bytes(out)[::-1]
    mp4_path = os.path.join(OUT_DIR, "ghost_cr.mp4")
    with open(mp4_path, "wb") as f:
        f.write(recovered)
    print(f"[+] Decrypted pink_grave -> {mp4_path} ({len(recovered)} bytes)")

    # Quick file-type sanity check
    if recovered[:4] == b"ftyp" or recovered[4:8] == b"ftyp":
        print("[+] File starts with MP4 ftyp signature")
    return mp4_path


def main():
    ensure_clean_outdir()
    extract_zip()
    layer2 = decrypt_layer1()
    pink_b64, exe_path = extract_payloads(layer2)
    pyc_path = extract_python_bytecode(exe_path)
    analyze_bytecode(pyc_path)
    mp4_path = decrypt_pink_grave(pink_b64)
    print(f"\n[+] Done. Inspect: {mp4_path}")


if __name__ == "__main__":
    main()
