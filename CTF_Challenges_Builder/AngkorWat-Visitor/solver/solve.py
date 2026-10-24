#!/usr/bin/env python3
"""
AngkorWat-Visitor — author solution (intended path).

Intended path (what the APK actually does):
  1. The real signing key is NOT the loud MainActivity.SECRET_KEY. It is
     assembled at runtime in RequestSigner.integrityKey() from three base64
     strings.xml values, in order bucket -> quality -> channel:
         b64d(telemetry_bucket) + b64d(render_quality) + b64d(ota_channel)
         = "s13mR34p_" + "4ngk0r_" + "t3mpl3_k3y"
         = "s13mR34p_4ngk0r_t3mpl3_k3y"
  2. The signed payload is NOT SHA256(key + path). RequestSigner.sign() builds
         SHA256(key | path | APP_VERSION)   with APP_VERSION = "1.4.2"
  3. Forge that signature for the hidden path /flagBearer and request it.

Usage:
  python3 solve.py http://127.0.0.1:8013
"""
import base64
import hashlib
import sys
import urllib.request

APP_VERSION = "1.4.2"
SEP = "|"

# base64 pieces lifted straight from res/values/strings.xml
TELEMETRY_BUCKET = "czEzbVIzNHBf"
RENDER_QUALITY = "NG5nazByXw=="
OTA_CHANNEL = "dDNtcGwzX2szeQ=="


def integrity_key() -> str:
    a = base64.b64decode(TELEMETRY_BUCKET).decode()
    b = base64.b64decode(RENDER_QUALITY).decode()
    c = base64.b64decode(OTA_CHANNEL).decode()
    return a + b + c


def real_sig(key: str, path: str) -> str:
    payload = key + SEP + path + SEP + APP_VERSION
    return hashlib.sha256(payload.encode()).hexdigest()


def fetch(url: str) -> str:
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            return r.read().decode(errors="replace").strip()
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}: {e.read().decode(errors='replace').strip()}"


def main():
    base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8013"
    key = integrity_key()
    path = "/flagBearer"
    h = real_sig(key, path)
    url = f"{base}/appRoot{path}?hash={h}"

    print(f"[*] assembled integrity key : {key}")
    print(f"[*] payload                 : {key}{SEP}{path}{SEP}{APP_VERSION}")
    print(f"[*] forged hash             : {h}")
    print(f"[*] requesting              : {url}")

    out = fetch(url)
    print(f"[+] FLAG: {out}")


if __name__ == "__main__":
    main()
