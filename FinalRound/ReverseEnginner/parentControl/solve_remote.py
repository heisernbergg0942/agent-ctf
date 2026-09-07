import hmac, hashlib, re, sys
from pwn import *

context.log_level = 'info'

urls = [b'97b.jwzd', b'6b.2oxsl', b'go37.bd.9', b'tntn.67d', b'knano.7']

def compute(nonce_hex, key, mode):
    if mode == 'hexstr':
        msg = nonce_hex.encode()
    elif mode == 'raw':
        msg = bytes.fromhex(nonce_hex)
    return hmac.new(key, msg, hashlib.sha256).hexdigest()

def attempt(urls_order, mode, reverse_submit=False):
    r = remote('54.179.146.251', 31395, timeout=10)
    r.recvuntil(b'SELECT> ')
    r.sendline(b'5')
    data = r.recvuntil(b'HMAC #1> ', timeout=5).decode(errors='replace')
    print(data)
    m = re.search(r'NONCE=([0-9a-f]+)', data)
    nonce = m.group(1)
    print("nonce:", nonce)
    order = urls_order[::-1] if reverse_submit else urls_order
    resp_all = ""
    for i, u in enumerate(order, 1):
        h = compute(nonce, u, mode)
        r.sendline(h.encode())
        try:
            chunk = r.recvuntil(f"HMAC #{i+1}> ".encode(), timeout=3).decode(errors='replace')
        except Exception:
            chunk = r.recv(timeout=3).decode(errors='replace')
        resp_all += chunk
        print(f"[{mode} order={'rev' if reverse_submit else 'fwd'}] after HMAC#{i} ({u}): {chunk[:200]}")
        if 'CNCC' in chunk or 'flag' in chunk.lower() or 'FLAG' in chunk:
            print("FLAG FOUND:", chunk)
            r.close()
            return True
        if 'Invalid' in chunk or 'incorrect' in chunk.lower() or 'wrong' in chunk.lower() or 'fail' in chunk.lower():
            print("Rejected at HMAC#", i)
            r.close()
            return False
    r.close()
    return False

if __name__ == "__main__":
    for mode in ['hexstr', 'raw']:
        for rev in [False, True]:
            print("="*60, mode, rev)
            try:
                ok = attempt(urls, mode, rev)
                if ok:
                    sys.exit(0)
            except Exception as e:
                print("error:", e)
