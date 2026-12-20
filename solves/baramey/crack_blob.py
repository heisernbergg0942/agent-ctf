#!/usr/bin/env python3
import base64, hashlib, json, sys, time
from multiprocessing import Pool
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

B=json.loads(base64.b64decode(open("brandkit.b64").read().strip()))
SALT=base64.b64decode(B["salt"]); IV=base64.b64decode(B["iv"]); CT=base64.b64decode(B["ct"])
ITER=B["iter"]

def test(pw):
    k=hashlib.pbkdf2_hmac("sha256", pw.encode(), SALT, ITER, dklen=32)
    if len(IV)==12:
        try:
            pt=AESGCM(k).decrypt(IV, CT, None)
            return (pw, pt)
        except Exception: return None
    try:
        pt=Cipher(algorithms.AES(k), modes.CBC(IV)).decryptor().update(CT)
        pad=pt[-1]
        if 0<pad<=16: pt=pt[:-pad]
        if all(32<=b<127 or b in (9,10,13) for b in pt): return (pw, pt)
    except Exception: pass
    return None

if __name__=="__main__":
    wl=sys.argv[1]; n=0; t0=time.time()
    with open(wl, "r", errors="ignore") as fh, Pool(int(sys.argv[2]) if len(sys.argv)>2 else 8) as p:
        batch=[]
        for line in fh:
            w=line.rstrip("\n")
            if not w: continue
            batch.append(w); n+=1
            if len(batch)==2000:
                for r in p.imap_unordered(test, batch):
                    if r: print("HIT", r[0], r[1]); sys.exit(0)
                batch=[]; print(f"  {n} tested {time.time()-t0:.0f}s", flush=True)
        if batch:
            for r in p.imap_unordered(test, batch):
                if r: print("HIT", r[0], r[1]); sys.exit(0)
    print("exhausted", n)
