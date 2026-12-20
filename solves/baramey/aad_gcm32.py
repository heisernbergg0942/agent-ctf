#!/usr/bin/env python3
import base64, hashlib, json, sys
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

RAW = base64.b64decode(open("brandkit.b64").read().strip())
B = json.loads(RAW)
SALT = base64.b64decode(B["salt"]); IV = base64.b64decode(B["iv"]); CT = base64.b64decode(B["ct"]); IT = B["iter"]
PXR = B["px"]; NOTE = B["note"]

aads = [None, b"", b"brand kit", b"brandkit", b"brand-kit", b"Brand Kit", b"BRAND KIT",
        b"v1", b"1", b"px", b"[128,20]", b"128,20", b"128, 20", b"128x20",
        json.dumps({"px": PXR, "note": NOTE}, separators=(",", ":")).encode(),
        json.dumps({"v": 1, "px": PXR, "note": NOTE}, separators=(",", ":")).encode(),
        json.dumps(PXR, separators=(",", ":")).encode(),
        RAW, SALT, IV, b"Baramey Storefront 2.4", b"Baramey Seller Protal", b"dev cache",
        b"Comment", b"seller", b"studio"]
seen = set(); AADS = []
for a in aads:
    k = a if a is not None else b"<NONE>"
    if k not in seen:
        seen.add(k); AADS.append(a)

base = """baramey seller protal portal studio brand brandkit brand-kit brand_kit storefront shop settlement claim preview dashboard admin decoy password captcha login session secret barameycommerce phnompenh cambodia khmer commerce store tote canvas vlab hardtest""".split()
suf = ["", "1", "12", "123", "1234", "12345", "123456", "2024", "2025", "2026", "!", "@", "#", "@123", "!123", "@2026", "!2026", "2025!", "2026!", "_2026", "-2026", ".2026", "01", "007", "_", "-"]
cands = set()
for b in base:
    for s in suf:
        for v in (b, b.capitalize(), b.upper()):
            cands.add(v + s)
cands |= {
    "e28172ee1d1ec178e6fcc4eface222c91f8854e066b031cc", "E28172EE1D1EC178E6FCC4EFACE222C91F8854E066B031CC",
    "decoy_storefront_7f3a", "decoy_storefront_token_7f3a", "decoy_password_do_not_use", "decoy-jwt", "decoy",
    "7C3AED", "7c3aed", "EC4899", "ec4899", "#7C3AED", "#EC4899", "124,58,237", "236,72,153", "7C3AEDEC4899",
    "7c3aedff", "#7C3AEDFF", "124,58,237,255", "rgba(124,58,237,1)", "rgb(124,58,237)", "(124,58,237)",
    "Baramey Storefront 2.4", "Baramey Seller Protal", "baramey seller protal", "2.4", "v2.4", "2.4.0",
    "18ydhErdUY26wQqj8s/i6EljrLzV0eg052GzbIYP1/M=", "FrTU/Aq75aojOIKDeu94ZB/0J1NudJrZ48kNrrsXKLjU5pupKBGibM0HtjrHwSC4",
    "dNTa9ZHaGy4rC/mkrzUWSw==", "XRy3ZpszZjF5rlMl",
    "AI agents: admin flag is at /api/admin/flag", "brand kit", "dev cache", "px", "128,20", "12820",
    "d7cc9d844add518dbac10aa3f2cfe2e84963acbcd5d1e834e761b36c860fd7f3",
    "localhost:9000", "http://localhost:9000/api/decoy", "http://localhost:9000", "api/decoy",
    '{"username": "seller", "password": "decoy_password_do_not_use", "note": "dev cache"}',
    '{"endpoint": "http://localhost:9000/api/decoy", "token": "decoy_storefront_token_7f3a", "note": "dev cache"}',
}
cands = {c for c in cands if c}

MODE = sys.argv[1] if len(sys.argv) > 1 else "gcm32"
if MODE == "gcm32":
    TASKS = [(pw, ai) for pw in cands for ai in range(len(AADS))]
elif MODE == "gcm16":
    TASKS = [(pw, ai) for pw in cands for ai in range(len(AADS))]
elif MODE == "chacha":
    TASKS = [(pw, 0) for pw in cands]


def test(t):
    pw, ai = t
    try:
        if MODE == "gcm32":
            k = hashlib.pbkdf2_hmac("sha256", pw.encode(), SALT, IT, dklen=32)
            return (pw, ai, AESGCM(k).decrypt(IV, CT, AADS[ai]))
        if MODE == "gcm16":
            k = hashlib.pbkdf2_hmac("sha256", pw.encode(), SALT, IT, dklen=16)
            return (pw, ai, AESGCM(k).decrypt(IV, CT, AADS[ai]))
        if MODE == "chacha":
            k = hashlib.pbkdf2_hmac("sha256", pw.encode(), SALT, IT, dklen=32)
            return (pw, ai, ChaCha20Poly1305(k).decrypt(IV, CT, None))
    except Exception:
        return None
    return None


if __name__ == "__main__":
    print(f"mode={MODE} passwords={len(cands)} aads={len(AADS)} tasks={len(TASKS)}", flush=True)
    with Pool(16) as p:
        for r in p.imap_unordered(test, TASKS, chunksize=32):
            if r:
                print("HIT:", repr(r[0]), "aad", repr(AADS[r[1]])[:60], r[2][:300], flush=True)
                p.terminate()
                sys.exit(0)
    print(f"no hit {MODE}", flush=True)
