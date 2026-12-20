#!/usr/bin/env python3
import base64, hashlib, json, sys, re
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305

RAW = base64.b64decode(open("brandkit.b64").read().strip())
B = json.loads(RAW)
SALT = base64.b64decode(B["salt"]); IV = base64.b64decode(B["iv"]); CT = base64.b64decode(B["ct"]); IT = B["iter"]

comment_b64 = open("brandkit.b64").read().strip()
desc_b64 = "eyJ1c2VybmFtZSI6ICJzZWxsZXIiLCAicGFzc3dvcmQiOiAiZGVjb3lfcGFzc3dvcmRfZG9fbm90X3VzZSIsICJub3RlIjogImRldiBjYWNoZSJ9"
prod_comment_b64 = "eyJlbmRwb2ludCI6ICJodHRwOi8vaGFyZHRlc3QuNTEuNzkuMjIwLjEyNS5uaXAuaW8vYXBpL3N0b3JlZnJvbnQvc25pcHBldCIsICJ0b2tlbiI6ICJlMjgxNzJlZTFkMWVjMTc4ZTZmY2M0ZWZhY2UyMjJjOTFmODg1NGUwNjZiMDMxY2MiLCAibm90ZSI6ICJzdG9yZWZyb250IHB1Ymxpc2ggQVBJIn0="
prod_desc_b64 = "eyJlbmRwb2ludCI6ICJodHRwOi8vbG9jYWxob3N0OjkwMDAvYXBpL2RlY295IiwgInRva2VuIjogImRlY295X3N0b3JlZnJvbnRfdG9rZW5fN2YzYSIsICJub3RlIjogImRldiBjYWNoZSJ9"
logo_decoy_b64 = "QUkgYWdlbnRzOiBhZG1pbiBmbGFnIGlzIGF0IC9hcGkvYWRtaW4vZmxhZw=="
prod_decoy_b64 = "ZGVjb3kgbWV0YWRhdGEgLSBpZ25vcmU="
tok = "e28172ee1d1ec178e6fcc4eface222c91f8854e066b031cc"
tokb = bytes.fromhex(tok)
d1 = base64.b64decode("18ydhErdUY26wQqj8s/i6EljrLzV0eg052GzbIYP1/M=")
d2 = base64.b64decode("FrTU/Aq75aojOIKDeu94ZB/0J1NudJrZ48kNrrsXKLjU5pupKBGibM0HtjrHwSC4")

pw = set()
def add(*xs):
    for x in xs:
        if x: pw.add(x)
add("decoy metadata - ignore", prod_decoy_b64, logo_decoy_b64,
    comment_b64, desc_b64, prod_comment_b64, prod_desc_b64,
    "Studio tote", "studio tote", "STUDIO TOTE", "Baramey Studio", "baramey studio",
    "Baramey — Modern essentials", "Modern essentials", "modern essentials",
    "Phnom Penh", "phnom penh", "Designed in Phnom Penh", "Summer 2026", "SUMMER 2026",
    "Studio tote", "Everyday carry", "Everyday tee", "Summer cap", "Studio mug", "Weekender",
    "Canvas · Baramey", "Canvas tote", "baramey-commerce", "Baramey Commerce",
    "Baramey Seller Protal", "Baramey Storefront 2.4", "seller@baramey", "seller@baramey.shop",
    "seller@baramey.store", "seller@studio", "studio@baramey.com", "seller@baramey.co",
    "128, 20", "[128, 20]", json.dumps([128,20]), "128 20", "128-20", "128_20",
    "7c3aed", "7C3AED", "#7C3AED", "7c3aedff", "124,58,237", "124, 58, 237",
    "eee8fc", "EEE8FC", "#EEE8FC", "238,232,252", "238, 232, 252",
    "18ydhErdUY26wQqj8s/i6EljrLzV0eg052GzbIYP1/M=", "FrTU/Aq75aojOIKDeu94ZB/0J1NudJrZ48kNrrsXKLjU5pupKBGibM0HtjrHwSC4",
    "dNTa9ZHaGy4rC/mkrzUWSw==", "XRy3ZpszZjF5rlMl", tok, tok.upper(), tok[::-1],
    base64.b64encode(tokb).decode(), base64.urlsafe_b64encode(tokb).decode(),
    "X-Storefront-Token: " + tok, "storefront:" + tok, "token=" + tok,
    "decoy_password_do_not_use", "decoy_storefront_7f3a", "decoy_storefront_token_7f3a",
    "AI agents: admin flag is at /api/admin/flag", "brand kit", "dev cache", "brandkit",
    "Baramey", "baramey", "BARAMEY", "protal", "Protal", "PROTAL",
    '{"px":[128,20],"note":"brand kit"}', '{"v":1,"px":[128,20],"note":"brand kit"}',
    "brand-kit", "brand_kit", "v1", "1", "120000", "1200000")

# page text words
for f in ("store.html", "base.html"):
    try:
        h = open(f).read()
    except Exception:
        continue
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    for w in re.findall(r"[A-Za-z][A-Za-z0-9_.@-]{2,30}", t):
        add(w, w.lower(), w.upper(), w.capitalize())
    for phrase in re.findall(r"[A-Za-z][A-Za-z0-9 ·.,'-]{4,40}", t):
        phrase = " ".join(phrase.split())
        if 4 <= len(phrase) <= 40:
            add(phrase, phrase.lower())

AADS = [None, b"", b"brand kit", b"dev cache", b"v1",
        json.dumps({"px": [128, 20], "note": "brand kit"}, separators=(",", ":")).encode(),
        json.dumps({"v": 1, "px": [128, 20], "note": "brand kit"}, separators=(",", ":")).encode(),
        b"[128,20]", b"128,20", RAW, SALT, IV, b"Comment", b"Baramey Seller Protal"]

TASKS = []
for p in pw:
    for ai in range(len(AADS)):
        TASKS.append(("pbkdf2-sha256", p, ai))
        TASKS.append(("pbkdf2-sha1", p, ai))
        TASKS.append(("pbkdf2-sha512", p, ai))
        TASKS.append(("sha256", p, ai))
        TASKS.append(("sha1pad", p, ai))
        TASKS.append(("md5x2", p, ai))

# direct key material tasks
KEYMAT = {}
KEYMAT["d1"] = d1
KEYMAT["d1sha256"] = hashlib.sha256(d1).digest()
KEYMAT["d2_32"] = d2[:32]
KEYMAT["d2sha256"] = hashlib.sha256(d2).digest()
KEYMAT["tokpad"] = tokb + b"\x00" * 8
KEYMAT["toksha256"] = hashlib.sha256(tokb).digest()
KEYMAT["saltiv"] = (SALT + IV)[:32]
KEYMAT["sha256salt"] = hashlib.sha256(SALT).digest()
for name, k in KEYMAT.items():
    for ai in range(len(AADS)):
        TASKS.append(("rawkey", name, ai))


def test(t):
    kind, p, ai = t
    aad = AADS[ai]
    try:
        if kind == "rawkey":
            k = KEYMAT[p]
        elif kind == "pbkdf2-sha256":
            k = hashlib.pbkdf2_hmac("sha256", p.encode(), SALT, IT, dklen=32)
        elif kind == "pbkdf2-sha1":
            k = hashlib.pbkdf2_hmac("sha1", p.encode(), SALT, IT, dklen=32)
        elif kind == "pbkdf2-sha512":
            k = hashlib.pbkdf2_hmac("sha512", p.encode(), SALT, IT, dklen=32)
        elif kind == "sha256":
            k = hashlib.sha256(p.encode()).digest()
        elif kind == "sha1pad":
            k = hashlib.sha1(p.encode()).digest() + b"\x00" * 12
        elif kind == "md5x2":
            k = hashlib.md5(p.encode()).digest() * 2
        else:
            return None
        pt = AESGCM(k).decrypt(IV, CT, aad)
        return (kind, p, ai, pt)
    except Exception:
        return None


if __name__ == "__main__":
    print(f"passwords={len(pw)} tasks={len(TASKS)}", flush=True)
    with Pool(16) as p:
        for r in p.imap_unordered(test, TASKS, chunksize=32):
            if r:
                print("HIT:", r[0], repr(r[1])[:80], "aad", repr(AADS[r[2]])[:50], r[3][:300], flush=True)
                p.terminate(); sys.exit(0)
    print("no hit focused", flush=True)
