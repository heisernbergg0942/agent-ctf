#!/usr/bin/env python3
import base64, hashlib, re, json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

def b64(s):
    return base64.b64decode(s)

d1 = b64("18ydhErdUY26wQqj8s/i6EljrLzV0eg052GzbIYP1/M=")
d2 = b64("FrTU/Aq75aojOIKDeu94ZB/0J1NudJrZ48kNrrsXKLjU5pupKBGibM0HtjrHwSC4")
tok = bytes.fromhex("e28172ee1d1ec178e6fcc4eface222c91f8854e066b031cc")
BS = json.loads(base64.b64decode(open("brandkit.b64").read().strip()))
SALT = b64(BS["salt"]); BIV = b64(BS["iv"])

pwds = ["decoy_password_do_not_use", "seller", "decoy_storefront_7f3a",
        "decoy_storefront_token_7f3a", "baramey", "protal", "studio",
        "Baramey Seller Protal", "dev cache", "brand kit"]

keys = {}
keys["d1"] = d1
keys["d1_sha256"] = hashlib.sha256(d1).digest()
keys["d2_32"] = d2[:32]
keys["d2_sha256"] = hashlib.sha256(d2).digest()
keys["tok_pad"] = tok + b"\0" * 8
keys["tok_sha256"] = hashlib.sha256(tok).digest()
keys["zero32"] = b"\0" * 32
for p in pwds:
    keys["sha256:" + p] = hashlib.sha256(p.encode()).digest()
    keys["md5x2:" + p] = hashlib.md5(p.encode()).digest() * 2
    keys["pbkdf2salt:" + p] = hashlib.pbkdf2_hmac("sha256", p.encode(), SALT, 120000, dklen=32)
    keys["pbkdf2biv:" + p] = hashlib.pbkdf2_hmac("sha256", p.encode(), BIV, 120000, dklen=32)
    keys["sha1pad:" + p] = hashlib.sha1(p.encode()).digest() + b"\0" * 12

blobs = []
for f in ("login_fresh.html", "store.html"):
    h = open(f).read()
    for m in re.findall(r"<!--\s*cache-key:\s*(\S+)\s*-->", h):
        blobs.append(("ck", m, base64.b64decode(m)))
    for m in re.findall(r"<!--\s*([A-Z2-7]{40,})\s*-->", h):
        blobs.append(("b32", m, base64.b32decode(m)))
print("blobs:", len(blobs), "keys:", len(keys))

def try_gcm(k, nonce, ct, aad=None):
    try:
        return AESGCM(k).decrypt(nonce, ct, aad)
    except Exception:
        return None

def try_cbc(k, iv, ct):
    if len(ct) % 16: return None
    try:
        dec = Cipher(algorithms.AES(k), modes.CBC(iv)).decryptor()
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            return pt[:-pad]
    except Exception:
        pass
    return None

hits = 0
for typ, s, b in blobs:
    layouts = []
    if len(b) >= 28:
        layouts.append(("n12_first", b[:12], b[12:]))
        layouts.append(("n12_last", b[-12:], b[:-12]))
        layouts.append(("n12_iv", BIV, b))
    if len(b) >= 16:
        layouts.append(("cbc_iv16", b[:16], b[16:]))
    for kn, k in keys.items():
        if len(k) not in (16, 24, 32): continue
        for ln, nonce, ct in layouts:
            if ln.startswith("cbc"):
                pt = try_cbc(k, nonce, ct)
            else:
                pt = try_gcm(k, nonce, ct)
            if pt is not None:
                print("HIT", typ, s[:24], kn, ln, pt[:120]); hits += 1
        if len(k) == 32 and typ == "ck":
            for ln, nonce, ct in layouts[:2]:
                try:
                    pt = ChaCha20Poly1305(k).decrypt(nonce, ct, None)
                    print("HIT chacha", typ, s[:24], kn, ln, pt[:120]); hits += 1
                except Exception:
                    pass
print("hits", hits)
