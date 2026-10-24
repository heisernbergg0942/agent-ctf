#!/usr/bin/env python3
"""FlagYard - incunabula: connect, capture the instance, recover the flag.

Self-contained: no third-party modules required (numpy is used if present, only to make
the table lookup faster).  Run it where the challenge is reachable:

    python3 remote_solve.py                       # connect and solve
    python3 remote_solve.py --host H --port N     # different endpoint
    python3 remote_solve.py --file instance.txt   # solve a saved capture instead

See solve.py for the full write-up of the attack.  In short: the public key is
roots[i] = primes[i]^(1/s) mod p, a ciphertext is the subset product
prod roots[i]**bit_i, and each one hides only 64 bits = 8 printable ASCII bytes of the
flag.  A subset product splits down the middle, so we tabulate the low four bytes,
stream the high four against c * B^-1 (built from precomputed inverse roots, so no
per-candidate inversion), and confirm each hit by re-encrypting under the public key.
"""
import argparse, ast, re, socket, sys, time

MASK64 = (1 << 64) - 1
TIERS = [
    bytes([0]) + b'abcdefghijklmnopqrstuvwxyz0123456789_{}-',
    bytes([0]) + b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}-!?.,',
    bytes([0]) + bytes(range(0x20, 0x7f)),
]
try:
    import numpy as np
except ImportError:
    np = None


def capture(host, port, timeout=120, min_bytes=2000):
    """Read chal.py's stdout off the socket until the ciphertext list is complete."""
    s = socket.create_connection((host, port), timeout=30)
    s.settimeout(timeout)
    buf, deadline = b'', time.time() + timeout
    while time.time() < deadline:
        try:
            d = s.recv(65536)
        except socket.timeout:
            break
        if not d:
            break
        buf += d
        if len(buf) > min_bytes and buf.count(b']') >= 2 and buf.rstrip().endswith(b']'):
            break
    s.close()
    print(f'[*] captured {len(buf)} bytes', file=sys.stderr)
    return buf.decode(errors='replace')


def parse_instance(text):
    d = ast.literal_eval(re.search(r'\{.*?\}', text, re.S).group(0))
    tail = text[text.index('}', text.index('{')) + 1:]
    cts = ast.literal_eval(re.search(r'\[.*\]', tail, re.S).group(0))
    return int(d['p']), [int(x) for x in d['primes']], [int(x) for x in d['roots']], [int(c) for c in cts]


def byte_elements(roots, p, alphabet, invert=False):
    base = [pow(r, -1, p) for r in roots] if invert else list(roots)
    cols = []
    for j in range(8):
        col = []
        for v in alphabet:
            acc = 1
            for k in range(8):
                if v >> k & 1:
                    acc = acc * base[8 * j + k] % p
            col.append(acc)
        cols.append(col)
    return cols


def walk(cols, p, seed=1):
    """Yield (index, product mod p) over every combination of the four columns."""
    c0, c1, c2, c3 = cols
    n, off = len(c0), 0
    for e3 in c3:
        a3 = seed * e3 % p
        for e2 in c2:
            a2 = a3 * e2 % p
            for e1 in c1:
                a1 = a2 * e1 % p
                for i0, e0 in enumerate(c0):
                    yield off + i0, a1 * e0 % p
                off += n


def exact_product(cols, idx, p, seed=1):
    n, acc, digits = len(cols[0]), seed, []
    for col in cols:
        idx, i = divmod(idx, n)
        digits.append(i)
        acc = acc * col[i] % p
    return acc, digits


def encrypt_block(block, roots, p):
    c = 1
    for i in range(len(roots)):
        if block >> i & 1:
            c = c * roots[i] % p
    return c


def solve(p, primes, roots, cts):
    blocks = [None] * len(cts)
    for tier, alphabet in enumerate(TIERS):
        if all(b is not None for b in blocks):
            break
        n = len(alphabet)
        low = byte_elements(roots, p, alphabet)[:4]
        print(f'[*] tier {tier}: |alphabet|={n}, table={n**4:,} entries', file=sys.stderr)
        if np is not None:
            keys = np.empty(n ** 4, dtype=np.uint64)
            for idx, val in walk(low, p):
                keys[idx] = val & MASK64
            order = np.argsort(keys, kind='stable')
            skeys = keys[order]
        else:
            table = {}
            for idx, val in walk(low, p):
                table[val & MASK64] = idx

        for i, c in enumerate(cts):
            if blocks[i] is not None:
                continue
            high = byte_elements(roots, p, alphabet, invert=True)[4:]
            found = None
            for hidx, hval in walk(high, p, seed=c % p):
                key = hval & MASK64
                if np is not None:
                    j = int(np.searchsorted(skeys, np.uint64(key)))
                    cand = []
                    while j < skeys.size and int(skeys[j]) == key:
                        cand.append(int(order[j])); j += 1
                else:
                    cand = [table[key]] if key in table else []
                for lidx in cand:
                    lval, ldig = exact_product(low, lidx, p)
                    if lval != hval:
                        continue
                    _, hdig = exact_product(high, hidx, p, seed=c % p)
                    vs = [alphabet[k] for k in ldig] + [alphabet[k] for k in hdig]
                    block = int.from_bytes(bytes(vs), 'little')
                    if encrypt_block(block, roots, p) == c:
                        found = block
                        break
                if found is not None:
                    break
            blocks[i] = found
            print(f'    block {i}: ' + (repr(found.to_bytes(8, "little")) if found is not None
                                        else 'no match'), file=sys.stderr)

    if any(b is None for b in blocks):
        return None
    pt = 0
    for i, b in enumerate(blocks):
        pt |= b << (64 * i)
    return pt.to_bytes((pt.bit_length() + 7) // 8, 'big')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', default='tcp.flagyard.com')
    ap.add_argument('--port', type=int, default=18682)
    ap.add_argument('--file', help='solve a saved capture instead of connecting')
    ap.add_argument('--save', default='instance.txt')
    args = ap.parse_args()

    if args.file:
        text = open(args.file).read()
    else:
        text = capture(args.host, args.port)
        open(args.save, 'w').write(text)
        print(f'[*] saved to {args.save}', file=sys.stderr)

    p, primes, roots, cts = parse_instance(text)
    print(f'[*] p is {p.bit_length()} bits, {len(roots)} roots, {len(cts)} blocks', file=sys.stderr)
    flag = solve(p, primes, roots, cts)
    if flag is None:
        raise SystemExit('[-] a block matched no alphabet tier')
    print(f'[+] flag = {flag.decode(errors="replace")}')


if __name__ == '__main__':
    main()
