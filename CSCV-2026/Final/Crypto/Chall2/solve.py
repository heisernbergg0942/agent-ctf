#!/usr/bin/env python3
"""
Lacuna Research Vault (CSCV-2026 Final, Crypto/Chall2) solver.

Attack
------
For each connection the service builds a *fresh* instance:
    rows  = SHAKE256(b"lacuna/matrix/v1\\x00" || seed)  -> 512 rows of 256 bits
    b[i]  = parity(rows[i] & key) XOR noise[i]         (noise has weight 36, LSB order)
and hands out (seed, labels).  Recovering the 256-bit key from (A, b = A·x + e)
with |e| = 36 is exactly the Syndrome Decoding problem for
    (n, k, w) = (512, 256, 36).
Equivalent formulation: for a parity-check matrix H (256x512) with H·A = 0,
    H·e = s,  s = H·b.
We solve that ISD instance with the FloydZ/decoding Stern implementation
(8 parallel, independently seeded searches), recover e, then solve A·x = b+e.

Usage
-----
  # offline, from a captured archive
  python3 solve.py --instance instance.json

  # live (keeps the socket open while solving, then submits the key)
  python3 solve.py --host HOST --port 1337 --tls
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import time

DOMAIN = b"lacuna/matrix/v1\x00"

# ---------------------------------------------------------------- challenge math

def matrix(seed: bytes, samples: int, key_bytes: int):
    stream = hashlib.shake_256(DOMAIN + seed).digest(samples * key_bytes)
    return [int.from_bytes(stream[i:i + key_bytes], "little")
            for i in range(0, len(stream), key_bytes)]


def left_null_space(rows, n, k):
    """Return a basis of the left null space of the n x k matrix `rows`
    (each row an int of k bits).  Equivalent to kernel of the transpose."""
    M = [rows[i] | (1 << (k + i)) for i in range(n)]
    pivots = {}
    for i in range(n):
        r = M[i]
        while r & ((1 << k) - 1):
            p = (r & ((1 << k) - 1)).bit_length() - 1
            if p in pivots:
                r ^= pivots[p]
            else:
                pivots[p] = r
                M[i] = r
                break
        else:
            M[i] = r
    H = [(r >> k) for r in M if (r & ((1 << k) - 1)) == 0]
    return H


def solve_linear(rows, rhs, n, k):
    """Solve the n x k GF(2) system `rows` x = `rhs` (ints). Returns x or None."""
    mask = (1 << k) - 1
    piv = {}                       # pivot column -> augmented row (value | rhs<<k)
    for i in range(n):
        r = rows[i] | (((rhs >> i) & 1) << k)
        while r & mask:
            p = (r & mask).bit_length() - 1
            if p in piv:
                r ^= piv[p]
            else:
                piv[p] = r
                break
        else:
            if (r >> k) & 1:       # 0 == 1 -> inconsistent
                return None
    # reduce to RREF: eliminate each pivot column from every other pivot row,
    # walking columns high -> low so later rows stay reduced
    order = sorted(piv, reverse=True)
    for p in order:
        for q in order:
            if q != p and ((piv[q] >> p) & 1):
                piv[q] ^= piv[p]
    x = 0
    for p, r in piv.items():
        if (r >> k) & 1:
            x |= (1 << p)
    # verify
    for i in range(n):
        if ((rows[i] & x).bit_count() & 1) != ((rhs >> i) & 1):
            return None
    return x


def parse_archive(text):
    m = re.search(rb'Archive:\s*(\{.*?\})\s*(?:\n|$)', text)
    if not m:
        m = re.search(rb'(\{"labels".*?\})', text)
    if not m:
        raise SystemExit("could not find archive in: %r" % text[:300])
    return json.loads(m.group(1))


# ------------------------------------------------------------------ ISD bridge

CPP_TEMPLATE = r'''#include <gtest/gtest.h>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <iostream>
#include "../challenges/lacuna.h"
#include "stern.h"
#include "random.h"

TEST(Lacuna, stern) {
	const char *e = getenv("LACUNA_SEED");
	uint64_t sd = e ? (uint64_t) strtoull(e, nullptr, 10) : (uint64_t) time(nullptr);
	srand((unsigned) sd);
	random_seed(sd);
	std::cout << "SEED=" << sd << std::endl;
	static constexpr ConfigISD isdConfig{.n=n,.k=k,.q=2,.w=w,.p=__P__,.l=__L__,.c=0,.threads=1};
	static constexpr ConfigStern config{isdConfig, 16};
	Stern<isdConfig, config> stern{};
	stern.from_string(h, s);
	stern.run();
	std::cout << "CORRECT=" << stern.correct() << std::endl;
	std::cout << "SOL=";
	for (uint32_t j = 0; j < n; j++) std::cout << (stern.e.get(0, j) ? '1' : '0');
	std::cout << std::endl << std::flush;
	EXPECT_EQ(stern.correct(), true);
}
'''


def isd_solve(seed_hex, labels_hex, n, k, w, decoding_dir, nproc,
              p=2, l=13, deadline=None, log=print):
    seed = bytes.fromhex(seed_hex)
    key_bytes = k // 8
    rows = matrix(seed, n, key_bytes)
    b = int.from_bytes(bytes.fromhex(labels_hex), "little")
    assert b.bit_length() <= n

    log("[*] computing parity-check matrix H (%d x %d) ..." % (n - k, n))
    H = left_null_space(rows, n, k)
    assert len(H) == n - k, "left null space dim %d != %d" % (len(H), n - k)
    # verify H*A = 0
    for y in H:
        acc = 0
        x = y
        while x:
            i = (x & -x).bit_length() - 1
            acc ^= rows[i]
            x &= x - 1
        assert acc == 0
    s = 0
    for i, y in enumerate(H):
        if (y & b).bit_count() & 1:
            s |= (1 << i)
    log("[*] H*A=0 verified; syndrome ready")

    hs = "".join("".join('1' if (y >> j) & 1 else '0' for j in range(n)) for y in H)
    ss = "".join('1' if (s >> i) & 1 else '0' for i in range(len(H)))

    hdr = ('#ifndef LACUNA_H\n#define LACUNA_H\n#include <cstdint>\n'
           'constexpr uint64_t n = %d;\nconstexpr uint64_t k = %d;\n'
           'constexpr uint64_t w = %d;\nconstexpr const char *s = "%s";\n'
           'constexpr const char *h = "%s";\n#endif\n' % (n, k, w, ss, hs))
    chall_dir = os.path.join(decoding_dir, "tests", "mceliece", "challenges")
    open(os.path.join(chall_dir, "lacuna.h"), "w").write(hdr)
    cpp = CPP_TEMPLATE.replace("__P__", str(p)).replace("__L__", str(l))
    open(os.path.join(decoding_dir, "tests", "mceliece", "stern", "lacuna.cpp"), "w").write(cpp)

    cmake = os.environ.get("CMAKE_BIN", "cmake")
    log("[*] rebuilding ISD runner ...")
    subprocess.run([cmake, "--build", os.path.join(decoding_dir, "build"),
                    "--target", "mceliece_test_stern_lacuna", "-j", str(nproc)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    binp = os.path.join(decoding_dir, "build", "tests", "mceliece", "stern",
                        "mceliece_test_stern_lacuna")

    attempt = 0
    while True:
        attempt += 1
        base = int(time.time())
        procs, logs = [], []
        for i in range(nproc):
            lp = "/tmp/opencode/s.py.%d.%d.log" % (os.getpid(), i)
            logs.append(lp)
            f = open(lp, "wb")
            env = dict(os.environ, LACUNA_SEED=str(base + i * 104729 + attempt))
            procs.append((subprocess.Popen([binp, "--gtest_filter=Lacuna.stern"],
                                           stdout=f, stderr=subprocess.STDOUT, env=env), f, lp))
        log("[*] attempt %d: %d parallel Stern searches (p=%d l=%d)" % (attempt, nproc, p, l))
        e = None
        try:
            while e is None:
                time.sleep(3)
                for pr, f, lp in procs:
                    try:
                        data = open(lp, "rb").read()
                    except OSError:
                        continue
                    m = re.search(rb"CORRECT=1\b.*?SOL=([01]{%d})" % n, data, re.S)
                    if m:
                        e = m.group(1).decode()
                        break
                if deadline and time.time() > deadline:
                    break
                if e is None and all(pr.poll() is not None for pr, _, _ in procs):
                    break
        finally:
            for pr, f, lp in procs:
                if pr.poll() is None:
                    pr.kill()
                f.close()
        if e is not None:
            break
        if deadline and time.time() > deadline:
            raise SystemExit("ISD deadline exceeded")
        log("[!] attempt %d found nothing, retrying ..." % attempt)

    # bitstring is LSB-first over positions 0..n-1
    ev = 0
    for j, ch in enumerate(e):
        if ch == '1':
            ev |= (1 << j)
    # verify H*e == s
    chk = 0
    for i, y in enumerate(H):
        if (y & ev).bit_count() & 1:
            chk |= (1 << i)
    assert chk == s, "recovered e does not satisfy syndrome!"
    log("[+] error vector found, weight=%d" % ev.bit_count())
    return rows, b, ev


def recover_key(rows, b, ev, n, k):
    rhs = b ^ ev
    x = solve_linear(rows, rhs, n, k)
    if x is None:
        raise SystemExit("no solution for x")
    return x


# ------------------------------------------------------------------ networking

class Conn:
    def __init__(self, host, port, use_tls):
        s = socket.create_connection((host, port), timeout=30)
        if use_tls:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            s = ctx.wrap_socket(s, server_hostname=host)
        self.s = s

    def send(self, data):
        self.s.sendall(data)

    def read_until(self, needle, timeout=120):
        self.s.settimeout(timeout)
        buf = b""
        while needle not in buf:
            try:
                d = self.s.recv(65536)
            except socket.timeout:
                break
            if not d:
                break
            buf += d
        return buf

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", help="JSON file with seed/labels")
    ap.add_argument("--host")
    ap.add_argument("--port", type=int, default=1337)
    ap.add_argument("--tls", action="store_true")
    ap.add_argument("--n", type=int, default=512)
    ap.add_argument("--k", type=int, default=256)
    ap.add_argument("--w", type=int, default=36)
    ap.add_argument("--p", type=int, default=2)
    ap.add_argument("--l", type=int, default=13)
    ap.add_argument("--np", type=int, default=8)
    ap.add_argument("--decoding", default=os.environ.get("DECODING_DIR", "/tmp/opencode/decoding"))
    ap.add_argument("--timeout", type=int, default=0, help="ISD deadline seconds (0=unlimited)")
    args = ap.parse_args()

    conn = None
    if args.host:
        conn = Conn(args.host, args.port, args.tls)
        banner = conn.read_until(b"> ", timeout=30)
        print("[*] banner: %r" % banner[:200])
        conn.send(b"1\n")
        archive_raw = conn.read_until(b"}", timeout=30) or conn.read_until(b"\n", timeout=30)
        arch = parse_archive(banner + archive_raw)
        public = arch
    elif args.instance:
        public = json.load(open(args.instance))
    else:
        ap.error("need --instance or --host")

    print("[*] seed=%s..." % public["seed"][:16])
    deadline = time.time() + args.timeout if args.timeout else None
    rows, b, ev = isd_solve(public["seed"], public["labels"], args.n, args.k, args.w,
                            args.decoding, args.np, p=args.p, l=args.l, deadline=deadline)
    x = recover_key(rows, b, ev, args.n, args.k)
    key_hex = x.to_bytes(args.k // 8, "little").hex()
    print("[+] master key (hex): %s" % key_hex)

    if conn is not None:
        conn.send(b"2\n")
        conn.read_until(b"Master key", timeout=15)
        conn.send(key_hex.encode() + b"\n")
        resp = conn.read_until(b"\n", timeout=15)
        print("[*] response: %r" % resp)
        m = re.search(rb"([A-Za-z0-9_]+\{[^}]+\})", resp)
        if m:
            print("[+] FLAG: %s" % m.group(1).decode())
        conn.close()
    return key_hex


if __name__ == "__main__":
    main()
