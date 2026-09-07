#!/usr/bin/env python3
"""Solver for FlagYard "Popcnt Oracle" (tcp.flagyard.com:15873).

Oracle: send x, receive popcount(x^d mod n). Sending x = c*a^e mod n yields
popcount(a*m mod n) for any multiplier a.

Attack:
  w_i  = popcount(y_i),       y_i = 2^i*m mod n
  w'_i = popcount(n - y_i)
  Doubling: no wrap => y_{i+1} = 2*y_i        => w unchanged (exactly)
            wrap    => n - y_{i+1} = 2(n-y_i) => w' unchanged (exactly)
  so w-change proves bit 1, w'-change proves bit 0.  Rare coincidences
  (both unchanged) are resolved by first-bit measurements of
  frac(a*y_i/n) for odd a = 3,5,7,... (two-channel again, exact thresholds).
"""
import re
import socket
import subprocess
import sys
from fractions import Fraction

HOST, PORT = "tcp.flagyard.com", 31045


class Remote:
    def __init__(self, host, port):
        self.s = socket.create_connection((host, port), timeout=120)
        self.buf = b""

    def _fill(self):
        data = self.s.recv(65536)
        if not data:
            raise EOFError("connection closed")
        self.buf += data

    def recv_until(self, token):
        while token not in self.buf:
            self._fill()
        i = self.buf.index(token) + len(token)
        out, self.buf = self.buf[:i], self.buf[i:]
        return out

    def send(self, data):
        self.s.sendall(data)

    def recv_all(self):
        out = self.buf
        self.s.settimeout(10)
        try:
            while True:
                d = self.s.recv(65536)
                if not d:
                    break
                out += d
        except (socket.timeout, TimeoutError):
            pass
        return out


class Local:
    def __init__(self, path):
        self.p = subprocess.Popen(
            [sys.executable, "-u", path],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        )
        self.buf = b""

    def _fill(self):
        ch = self.p.stdout.read(1)
        if not ch:
            raise EOFError("process exited")
        self.buf += ch

    def recv_until(self, token):
        while token not in self.buf:
            self._fill()
        i = self.buf.index(token) + len(token)
        out, self.buf = self.buf[:i], self.buf[i:]
        return out

    def send(self, data):
        self.p.stdin.write(data)
        self.p.stdin.flush()

    def recv_all(self):
        return self.recv_until(b"}")  # flag ends with }


def main():
    local = "--local" in sys.argv
    io = Local("prob.py") if local else Remote(HOST, PORT)

    banner = io.recv_until(b"x> ").decode()
    e = int(re.search(r"e = (\d+)", banner).group(1))
    n = int(re.search(r"n = (\d+)", banner).group(1))
    c = int(re.search(r"c = (\d+)", banner).group(1))
    L = n.bit_length()
    K = L + 30
    print(f"[+] e={e}, n is {L} bits, using K={K} expansion bits")

    pow2e = pow(2, e, n)
    P = [1] * (K + 2)
    for i in range(1, K + 2):
        P[i] = P[i - 1] * pow2e % n  # P[i] = 2^(e*i) mod n

    def query_many(xs):
        CH = 400
        vals = []
        for off in range(0, len(xs), CH):
            chunk = xs[off:off + CH]
            io.send(("".join(f"{x}\n" for x in chunk)).encode())
            for _ in chunk:
                resp = io.recv_until(b"x> ").decode()
                vals.append(int(re.findall(r"\d+", resp)[0]))
        return vals

    # two-channel doubling chain: multipliers +2^i and -2^i
    xs = []
    for i in range(K + 1):
        xs.append(c * P[i] % n)          # decrypts to  y_i
        xs.append(c * (n - P[i]) % n)    # decrypts to -y_i = n - y_i
    vals = query_many(xs)
    w = vals[0::2]
    wc = vals[1::2]
    print(f"[+] collected {len(w)} samples per channel")

    bits = [None] * (K + 1)  # bits[p], p = 1..K : binary expansion of m/n
    for i in range(K):
        if w[i + 1] != w[i]:
            bits[i + 1] = 1
        elif wc[i + 1] != wc[i]:
            bits[i + 1] = 0
    unknown = [p for p in range(1, K + 1) if bits[p] is None]
    print(f"[+] {sum(1 for b in bits if b == 1)} ones, "
          f"{sum(1 for b in bits if b == 0)} zeros, {len(unknown)} unknown")

    half = Fraction(1, 2)

    def measure_ba(a, i):
        """First bit of frac(a*y_i/n): 1/0, or None on coincidence."""
        ae = pow(a, e, n)
        nae = (n - ae) % n  # (-a)^e mod n
        xa0 = c * (ae * P[i] % n) % n
        xa1 = c * (ae * P[i + 1] % n) % n
        xc0 = c * (nae * P[i] % n) % n
        xc1 = c * (nae * P[i + 1] % n) % n
        za0, za1, ca0, ca1 = query_many([xa0, xa1, xc0, xc1])
        if za1 != za0:
            return 1
        if ca1 != ca0:
            return 0
        return None

    def intersects(il, ih, a, ba):
        # does [il,ih] meet any allowed interval of multiplier a with bit ba?
        for k in range(a):
            if max(il, Fraction(2 * k + ba, 2 * a)) <= min(ih, Fraction(2 * k + ba + 1, 2 * a)):
                return True
        return False

    def resolve(p):
        i = p - 1  # y_i/n = bits[p]/2 + rest, rest = 0.bits[p+1] bits[p+2]...
        base = 0
        rem = 1  # expansion tail < 1 ulp
        for t in range(p + 1, K + 1):
            if bits[t] == 1:
                base += 1 << (K - t)
            elif bits[t] is None:
                rem += 1 << (K - t)
        lo = Fraction(base, 1 << (K - i))
        hi = Fraction(base + rem, 1 << (K - i))
        # candidate intervals for y_i/n: bit 0 -> [lo,hi], bit 1 -> [lo+1/2,hi+1/2]
        alive = [True, True]
        a = 3
        while a <= 4001:
            ba = measure_ba(a, i)
            if ba is not None:
                for b in (0, 1):
                    if alive[b] and not intersects(lo + Fraction(b, 2), hi + Fraction(b, 2), a, ba):
                        alive[b] = False
                if alive == [True, False]:
                    return 0
                if alive == [False, True]:
                    return 1
                if alive == [False, False]:
                    pass  # inconsistent measurement, keep sampling multipliers
            a += 2
        raise RuntimeError(f"resolver stuck at bit {p}")

    extra = 0
    for p in list(unknown):
        before = query_many.count if False else None
        bits[p] = resolve(p)
        extra += 1
        print(f"[+] resolved unknown bit {p}/{K} -> {bits[p]} ({extra}/{len(unknown)})")

    B = 0
    for p in range(1, K + 1):
        if bits[p] == 1:
            B |= 1 << (K - p)
        elif bits[p] is None:
            raise RuntimeError(f"bit {p} still unknown")
    m0 = n * B >> K
    m = None
    for cand in (m0, m0 + 1, m0 - 1):
        if 0 <= cand < n and pow(cand, e, n) == c:
            m = cand
            break
    if m is None:
        print("[-] RSA verification failed for all candidates")
        sys.exit(1)
    print(f"[+] recovered m = {m}")

    io.send(f"{m}\n".encode())
    out = io.recv_all().decode(errors="replace")
    print(out)
    flag = re.search(r"[A-Za-z0-9_]{2,30}\{[^}\s]*\}", out)
    if flag:
        print(f"[+] FLAG: {flag.group(0)}")
    else:
        print("[-] flag not found in response (see raw output above)")


if __name__ == "__main__":
    main()
