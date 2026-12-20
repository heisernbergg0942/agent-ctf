#!/usr/bin/env python3
"""Baramey Seller Protal - extract the web credential exposed in the challenge PNGs.

Usage:
    python3 solve.py                       # extract + decode metadata only
    python3 solve.py --target URL          # also validate the token live

The logo.png metadata advertises a username/password pair that is explicitly a
decoy ("decoy_password_do_not_use").  The real, working web credential is the
storefront publish API token stored in media_product.png's Comment tEXt chunk.

The brand-kit blob in logo.png is AES-GCM/ PBKDF2-SHA256(120k) and is *not*
decryptable from anything present in the image (brand colour at px [128,20] was
tried in every representation, plus full rockyou); treat it as filler/decoy.
"""
import argparse
import base64
import json
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def png_text_chunks(path):
    """Return {keyword: value} for every tEXt/iTXt/zTXt chunk (no external deps)."""
    data = open(path, "rb").read()
    if not data.startswith(PNG_MAGIC):
        raise SystemExit(f"{path}: not a PNG")
    out = {}
    i = 8
    while i + 8 <= len(data):
        (length,) = struct.unpack(">I", data[i:i + 4])
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + length]
        if typ == b"tEXt":
            kw, _, val = body.partition(b"\x00")
            out[kw.decode("latin1")] = val.decode("latin1")
        elif typ == b"iTXt":
            kw, _, rest = body.partition(b"\x00")
            # compression flag, compression method, language tag, translated kw
            rest = rest[2:]
            _, _, rest = rest.partition(b"\x00")
            _, _, text = rest.partition(b"\x00")
            out[kw.decode("latin1")] = text.decode("utf-8", "replace")
        i += 12 + length
    return out


def b64json(value):
    return json.loads(base64.b64decode(value))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", help="base URL, e.g. http://host.nip.io")
    ap.add_argument("--logo", default="logo.png")
    ap.add_argument("--product", default="media_product.png")
    args = ap.parse_args()

    print("[*] logo.png metadata")
    logo = png_text_chunks(args.logo)
    for k, v in logo.items():
        print(f"    {k}: {v[:120]}")

    login = b64json(logo["Description"])
    print("\n[!] login pair advertised in logo.png Description:")
    print(f"    username = {login['username']!r}")
    print(f"    password = {login['password']!r}")
    print("    -> explicitly a DECOY; verified 401 'Invalid credentials.' on /login")
    print("    (brand kit Comment blob is AES-GCM/PBKDF2-120k and not decryptable"
          " from image-derived data)")

    print("\n[*] media_product.png metadata")
    prod = png_text_chunks(args.product)
    for k, v in prod.items():
        print(f"    {k}: {v[:120]}")

    store = b64json(prod["Comment"])
    decoy = b64json(prod["Description"])
    print("\n[+] REAL web credential (storefront publish API):")
    print(f"    endpoint = {store['endpoint']}")
    print(f"    header   = X-Storefront-Token: {store['token']}")
    print(f"    decoy token in Description = {decoy['token']} (invalid)")

    if args.target:
        import requests
        url = args.target.rstrip("/") + "/api/storefront/snippet"
        tok = store["token"]
        canary = "baramey-cred-check-4f19"
        r = requests.post(url, json={"snippet": canary},
                          headers={"X-Storefront-Token": tok}, timeout=10)
        ok = r.status_code == 200 and r.json().get("ok") is True
        reflected = canary in requests.get(
            args.target.rstrip("/") + "/store", timeout=10).text
        bad = requests.post(url, json={"snippet": "x"},
                            headers={"X-Storefront-Token": decoy["token"]}, timeout=10)
        print(f"\n[*] live check: real token POST -> {r.status_code} ok={ok}; reflected={reflected}")
        print(f"[*] live check: decoy token POST -> {bad.status_code} {bad.text.strip()}")
        # restore empty snippet
        requests.post(url, json={"snippet": ""},
                      headers={"X-Storefront-Token": tok}, timeout=10)
        if ok and reflected:
            print("[+] CREDENTIAL VERIFIED")
        else:
            print("[-] live verification failed (target may be down/changed)")
            return 1

    print(f"\n[+] CREDENTIAL: {store['token']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
