#!/usr/bin/env python3
"""
parentControl solve script - targets current remote instance.

Prior work (see solve_local.py, vm_full.txt, jni_onload.txt) recovered:
  - 5 "unlock URLs" that nativeEmergencyBypass validates via a custom VM/hash (targets in solve_z3.py)
  - Admin PIN 1337 (nativeCheckPin uses FNV-1a32, target 0xe760aec7)
  - The flag is issued by a remote HMAC-SHA256 challenge/response service:
    server sends NONCE=<hex>, client replies with HMAC-SHA256(key=url_i, msg=nonce) for each of the 5 URLs in order.

This script tries multiple encodings/orders against the CURRENT host:port until one is accepted.
"""
import hmac, hashlib, re, time, sys
from pwn import *

context.log_level = 'error'

HOST = '47.128.78.105'
PORT = 1339

urls = [b'97b.jwzd', b'6b.2oxsl', b'go37.bd.9', b'tntn.67d', b'knano.7']

def attempt(urls_order, mode, key_suffix=b""):
    r = remote(HOST, PORT, timeout=10)
    banner = r.recvuntil(b'SELECT> ', timeout=5).decode(errors='replace')
    r.sendline(b'5')
    data = r.recvuntil(b'HMAC #1> ', timeout=5).decode(errors='replace')
    m = re.search(r'NONCE=([0-9a-f]+)', data)
    if not m:
        r.close()
        return None, None, banner + data
    nonce = m.group(1)
    msg = nonce.encode() if mode == 'hexstr' else bytes.fromhex(nonce)
    full_resp = ""
    for i, u in enumerate(urls_order, 1):
        key = u + key_suffix
        h = hmac.new(key, msg, hashlib.sha256).hexdigest()
        r.sendline(h.encode())
        time.sleep(0.25)
        chunk = r.recv(timeout=3).decode(errors='replace')
        full_resp += chunk
        if 'DENIED' in chunk:
            r.close()
            return False, nonce, full_resp
        if 'CNCC' in chunk or 'GRANTED' in chunk or 'flag' in chunk.lower():
            r.close()
            return True, nonce, full_resp
    r.close()
    return None, nonce, full_resp

if __name__ == "__main__":
    combos = []
    for mode in ['hexstr', 'raw']:
        for order in [urls, urls[::-1]]:
            for suffix in [b"", b"\n"]:
                combos.append((mode, order, suffix))
    for mode, order, suffix in combos:
        try:
            ok, nonce, resp = attempt(order, mode, suffix)
        except Exception as e:
            print(f"mode={mode} order={'fwd' if order==urls else 'rev'} suffix={suffix!r} -> ERROR: {e}")
            continue
        print(f"mode={mode} order={'fwd' if order==urls else 'rev'} suffix={suffix!r} nonce={nonce} -> {ok}")
        if ok:
            print(resp)
            sys.exit(0)
        else:
            print("  resp tail:", resp[-200:].replace(chr(10),' | '))
    print("No combo succeeded.")
