#!/usr/bin/env python3
"""Event Horizon - reference solve (the intended path).

1. Play the hash-chain protocol for all `rounds`, recording (label, slot, byte) for dp and dq.
   One slot of EACH half is never sent; the chain value is locally verifiable, so the client
   always knows whether it is in step.
2. Recover the missing byte WITHOUT brute-forcing 256*e candidates:
   with dp = base + x*2^8s and the CRT relation k*p = e*dp + k - 1, integrality of p means
       k | (e*dp + k - 1)   <=>   x*S == -T (mod k),  S = e*2^8s, T = e*base + k - 1
   which pins x modulo k/gcd(S,k) -- usually uniquely, since k is often > 256. Then the
   candidate p is checked with n % p == 0. Cost: ~e iterations, seconds.
3. Factor, rebuild d, decrypt c.

Usage: python3 solve.py <host> <port>
       python3 solve.py --local        (spawns chal.py with BITS=1024)
"""

import hashlib
import os
import re
import socket
import subprocess
import sys
import time
from math import gcd

from Crypto.Util.number import inverse, long_to_bytes


class Conn:
    """Line-oriented client that can talk to a socket or to a spawned process."""

    def __init__(self, host=None, port=None, local=False):
        if local:
            env = dict(os.environ, BITS=os.environ.get("BITS", "1024"))
            self.proc = subprocess.Popen(
                [sys.executable, "chal.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                env=env, text=True, bufsize=1,
            )
            self.r, self.w = self.proc.stdout, self.proc.stdin
        else:
            self.sock = socket.create_connection((host, port))
            self.r = self.sock.makefile("r", encoding="utf-8", newline="\n")
            self.w = self.sock.makefile("w", encoding="utf-8", newline="\n")

    def readline(self):
        line = self.r.readline()
        if not line:
            raise EOFError("connection closed")
        return line.strip()

    def send(self, text):
        self.w.write(text + "\n")
        self.w.flush()


def play(conn):
    """Run the protocol; return (n, e, c, lens, known, rounds, chars)."""
    n = e = c = total = None
    lens = {}
    state = None
    chars = 0
    while state is None:
        line = conn.readline()
        chars += len(line) + 1
        if line.startswith("n = "):
            n = int(line[4:])
        elif line.startswith("e = "):
            e = int(line[4:])
        elif line.startswith("c = "):
            c = int(line[4:])
        elif line.startswith("dp_bytes = "):
            lens["dp"] = int(line[11:])
        elif line.startswith("dq_bytes = "):
            lens["dq"] = int(line[11:])
        elif line.startswith("rounds = "):
            total = int(line[9:])
        elif line.startswith("state = "):
            state = bytes.fromhex(line[8:])

    known = {"dp": {}, "dq": {}}
    rounds = 0
    for _ in range(total):
        conn.send(hashlib.sha256(state).hexdigest())
        line = conn.readline()
        chars += len(line) + 1
        m = re.match(r"byte (dp|dq) (\d+) = ([0-9a-f]{2})$", line)
        if not m:
            raise RuntimeError(f"unexpected reply: {line!r}")
        label, slot, val = m.group(1), int(m.group(2)), int(m.group(3), 16)
        line = conn.readline()
        chars += len(line) + 1
        if not line.startswith("state = "):
            raise RuntimeError(f"expected new state, got {line!r}")
        new_state = bytes.fromhex(line[8:])
        # the chain is locally verifiable: state_{i+1} = sha256(state_i || label || slot)
        if new_state != hashlib.sha256(state + label.encode() + bytes([slot])).digest():
            raise RuntimeError("chain check failed -- out of step")
        state = new_state
        known[label][slot] = val
        rounds += 1
    return n, e, c, lens, known, rounds, chars


def recover_factor(n, e, dp_len, known):
    """Assemble dp, then solve for the one missing byte via the linear congruence."""
    missing = [i for i in range(dp_len) if i not in known]
    if len(missing) != 1:
        raise RuntimeError(f"expected exactly 1 withheld slot, got {len(missing)}")
    slot = missing[0]

    base = 0
    for i in range(dp_len):
        if i in known:
            base |= known[i] << (8 * (dp_len - 1 - i))

    shift = 8 * (dp_len - 1 - slot)
    S = e << shift                      # e * 2^8s
    tried = 0
    for k in range(1, e):
        T = e * base + k - 1
        g = gcd(S % k if k > 1 else S, k) if k > 1 else 1
        if k > 1 and T % g != 0:
            continue
        if k == 1:
            x0, step = 0, 1
        else:
            mod = k // g
            x0 = (-(T // g) * inverse((S // g) % mod, mod)) % mod
            step = mod
        for x in range(x0, 256, step):
            tried += 1
            cand = T + x * S
            if cand <= 0 or cand % k:
                continue
            p = cand // k
            if p > 1 and n % p == 0:
                return p, slot, tried
    raise RuntimeError("no factor found")


def main():
    if "--local" in sys.argv:
        host = port = None
        local = True
    else:
        host, port = sys.argv[1], int(sys.argv[2])
        local = False

    t0 = time.time()
    conn = Conn(host, port, local)
    n, e, c, lens, known, rounds, chars = play(conn)
    t_play = time.time() - t0

    print(f"[*] n has {n.bit_length()} bits, e = {e}, dp/dq are {lens['dp']}/{lens['dq']} bytes")
    print(f"[*] protocol finished: {rounds} sequential rounds, "
          f"{len(known['dp'])}/{lens['dp']} dp bytes, {len(known['dq'])}/{lens['dq']} dq bytes, "
          f"{chars} chars of oracle output")
    for lab in ("dp", "dq"):
        miss = [i for i in range(lens[lab]) if i not in known[lab]]
        print(f"[*] missing {lab} slots: {miss}")
    print(f"[*] protocol wall-clock: {t_play:.2f}s (round trips cannot be batched)")

    t1 = time.time()
    p, slot, tried = recover_factor(n, e, lens["dp"], known["dp"])
    q, slot2, tried2 = recover_factor(n, e, lens["dq"], known["dq"])
    print(f"[*] withheld dp slot {slot}: {tried} congruence candidates; "
          f"withheld dq slot {slot2}: {tried2}  (all in {time.time() - t1:.2f}s)")
    print(f"[*] the two INDEPENDENT recoveries agree (p*q == n): {p * q == n}")
    assert p * q == n

    d = inverse(e, (p - 1) * (q - 1))
    m = pow(c, d, n)
    flag = long_to_bytes(m)
    print(f"[*] p*q == n: {p * q == n};  pow(m, e, n) == c: {pow(m, e, n) == c}")
    print(f"[+] FLAG: {flag.decode(errors='replace')}")


if __name__ == "__main__":
    main()
