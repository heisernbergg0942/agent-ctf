#!/usr/bin/env python3
import hashlib
import io
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ARTIFACT = ROOT / "artifact.zip"
EXPECTED_SHA256 = "fb7ce3f8b02b40c44e0e366324dd8bbf3323c29cd9668d75ccad6df4fd9d2159"


def main() -> None:
    digest = hashlib.sha256(ARTIFACT.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"[-] SHA-256 mismatch: {digest}")

    with zipfile.ZipFile(ARTIFACT) as outer:
        apk = outer.read("chatapp.apk")

    # The Kotlin Constants object is stored in classes3.dex. DEX strings are
    # length-prefixed, but the challenge value is plain ASCII and can be
    # recovered safely without executing the APK.
    with zipfile.ZipFile(io.BytesIO(apk)) as app:
        dex = app.read("classes3.dex")
    match = re.search(rb"sqlite3_forensics_[0-9]{4}", dex)
    if not match:
        raise SystemExit("[-] SECRET_MESSAGE was not found in classes3.dex")

    secret = match.group().decode("ascii")
    print(f"[+] Artifact SHA-256: {digest}")
    print(f"[+] SECRET_MESSAGE: {secret}")
    print(f"[+] FLAG: CSCV2026{{{secret}}}")


if __name__ == "__main__":
    main()
