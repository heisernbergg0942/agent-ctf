import hmac, hashlib, re, time, itertools, sys
from pwn import *

context.log_level = 'error'

urls = [b'97b.jwzd', b'6b.2oxsl', b'go37.bd.9', b'tntn.67d', b'knano.7']

def attempt(urls_order, mode, key_suffix=b""):
    r = remote('54.179.146.251', 31395, timeout=10)
    r.recvuntil(b'SELECT> ')
    r.sendline(b'5')
    data = r.recvuntil(b'HMAC #1> ', timeout=5).decode(errors='replace')
    m = re.search(r'NONCE=([0-9a-f]+)', data)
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
        ok, nonce, resp = attempt(order, mode, suffix)
        print(f"mode={mode} order={'fwd' if order==urls else 'rev'} suffix={suffix!r} nonce={nonce} -> {ok}")
        if ok:
            print(resp)
            sys.exit(0)
        else:
            # print tail of resp for diagnosis
            print("  resp tail:", resp[-150:].replace(chr(10),' | '))
