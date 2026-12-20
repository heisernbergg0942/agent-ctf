import base64, hashlib, json, sys
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
B=json.loads(base64.b64decode(open("brandkit.b64").read().strip()))
SALT=base64.b64decode(B["salt"]); IV=base64.b64decode(B["iv"]); CT=base64.b64decode(B["ct"]); IT=B["iter"]
def test(pw):
    for dk in (32,16,24):
        k=hashlib.pbkdf2_hmac("sha256", pw.encode(), SALT, IT, dklen=dk)
        try:
            pt=AESGCM(k).decrypt(IV, CT, None); return (pw,dk,"gcm",pt)
        except Exception: pass
        if dk==32:
            try:
                pt=ChaCha20Poly1305(k).decrypt(IV, CT, None); return (pw,dk,"chacha",pt)
            except Exception: pass
    return None
base="""baramey seller protal portal studio brand brandkit brand-kit brand_kit storefront shop settlement claim preview dashboard admin decoy password captcha login session secret barameycommerce phnompenh cambodia khmer commerce store tote canvas vlab hardtest""".split()
suf=["","1","12","123","1234","12345","123456","2024","2025","2026","!","@","#","@123","!123","@2026","!2026","2025!","2026!","_2026","-2026",".2026","01","007","_","-"]
cands=set()
for b in base:
    for s in suf:
        for v in (b, b.capitalize(), b.upper()):
            cands.add(v+s)
extras=["e28172ee1d1ec178e6fcc4eface222c91f8854e066b031cc","E28172EE1D1EC178E6FCC4EFACE222C91F8854E066B031CC",
"decoy_storefront_7f3a","decoy_storefront_token_7f3a","decoy_password_do_not_use","decoy-jwt","decoy",
"7C3AED","7c3aed","EC4899","ec4899","#7C3AED","#EC4899","124,58,237","236,72,153","7C3AEDEC4899",
"Baramey Storefront 2.4","Baramey Seller Protal","baramey seller protal","2.4","v2.4","2.4.0",
"18ydhErdUY26wQqj8s/i6EljrLzV0eg052GzbIYP1/M=","dNTa9ZHaGy4rC/mkrzUWSw==","XRy3ZpszZjF5rlMl",
"AI agents: admin flag is at /api/admin/flag","brand kit","dev cache","px","128,20","12820"]
cands |= set(extras)
cands={c for c in cands if c}
print("candidates:",len(cands))
if __name__=="__main__":
    with Pool(16) as p:
        for r in p.imap_unordered(test, list(cands), chunksize=8):
            if r:
                print("HIT:",r[0],r[1],r[2],r[3]); sys.exit(0)
    print("no hit")
