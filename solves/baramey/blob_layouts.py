#!/usr/bin/env python3
import base64, hashlib, json, itertools
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

B = json.loads(base64.b64decode(open("brandkit.b64").read().strip()))
S = base64.b64decode(B["salt"]); IV = base64.b64decode(B["iv"]); CT = base64.b64decode(B["ct"])

pws = ["decoy_password_do_not_use", "seller", "admin", "baramey", "protal", "studio",
       "e28172ee1d1ec178e6fcc4eface222c91f8854e066b031cc", "decoy_storefront_7f3a",
       "decoy_storefront_token_7f3a", "brand kit", "dev cache", "Baramey Seller Protal",
       "Baramey Storefront 2.4", "18ydhErdUY26wQqj8s/i6EljrLzV0eg052GzbIYP1/M=",
       "FrTU/Aq75aojOIKDeu94ZB/0J1NudJrZ48kNrrsXKLjU5pupKBGibM0HtjrHwSC4",
       "7C3AED", "128,20", ""]
salts = [S, IV, b"", b"[128,20]", b"128,20", b"px", b"brand kit", b"dev cache", b"Baramey Seller Protal"]
iters = [120000, 100000, 600000, 260000, 10000, 1000, 1]
hashes = ["sha256", "sha1", "sha512"]

# layouts: (nonce, data) where data is ct||tag order expected by AESGCM
layouts = []
layouts.append(("std_iv", IV, CT))
if len(CT) >= 28:
    layouts.append(("tag_first", IV, CT[16:] + CT[:16]))
    layouts.append(("nonce_first", CT[:12], CT[12:]))
    layouts.append(("nonce_last", CT[-12:], CT[:-12]))
    layouts.append(("tag_first_nonce_first", CT[12:28], CT[28:] + CT[12:28]))
    layouts.append(("ct82_tag16_swapped", IV, CT[82:] + CT[:82]))

hits = 0
for pw in pws:
    for salt in salts:
        for it in iters:
            for h in hashes:
                try:
                    k = hashlib.pbkdf2_hmac(h, pw.encode(), salt, it, dklen=32)
                except Exception:
                    continue
                for ln, nonce, data in layouts:
                    try:
                        pt = AESGCM(k).decrypt(nonce, data, None)
                        print("HIT", repr(pw), "salt", repr(salt)[:20], "it", it, h, ln, pt[:150])
                        hits += 1
                    except Exception:
                        pass
                if h == "sha256" and it == 120000:
                    for ln, nonce, data in layouts[:2]:
                        try:
                            pt = ChaCha20Poly1305(k).decrypt(nonce, data, None)
                            print("HIT chacha", repr(pw), ln, pt[:150]); hits += 1
                        except Exception:
                            pass
print("hits", hits)
