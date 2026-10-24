#!/usr/bin/env python3
"""
POCTF 2026 Wave 1 - "The Apparatus, Invocation" (Misc, 101 pts)

7x7 Lights-Out over GF(2).  Two things matter:

1. The inscription says "each press stirs the four cardinal neighbors", but the
   page's own JS is
        const offsets = [[0,0],[-1,0],[1,0],[0,-1],[0,1]];
   i.e. a press toggles the cell ITSELF plus its four cardinal neighbours.
   (Neighbours-only makes this board unsolvable - the code is ground truth.)

2. The board is per-team and is embedded in the page as `initialBits`
   (a 49-element row-major 0/1 array).

Solve A x = b over GF(2); the final click POSTs
    <path>/complete   {"clicks":[{"r":r,"c":c},...]}

Usage:
    python3 solve.py page.html [--post <cookie>]
    python3 solve.py --bits 1,1,1,0,...
"""
import argparse
import json
import re
import sys
import urllib.request

N = 7
OFFSETS = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))  # the page's real rule


def build_A():
    A = [[0] * (N * N) for _ in range(N * N)]
    for r in range(N):
        for c in range(N):
            j = r * N + c
            for dr, dc in OFFSETS:
                rr, cc = r + dr, c + dc
                if 0 <= rr < N and 0 <= cc < N:
                    A[rr * N + cc][j] ^= 1
    return A


def gauss(A, b):
    m = len(b)
    mat = [A[i][:] + [b[i]] for i in range(m)]
    piv, row = [], 0
    for col in range(m):
        p = next((r for r in range(row, m) if mat[r][col]), None)
        if p is None:
            continue
        mat[row], mat[p] = mat[p], mat[row]
        for r in range(m):
            if r != row and mat[r][col]:
                mat[r] = [x ^ y for x, y in zip(mat[r], mat[row])]
        piv.append(col)
        row += 1
        if row == m:
            break
    for r in range(row, m):
        if mat[r][-1]:
            return None, None
    x = [0] * m
    for r, col in enumerate(piv):
        x[col] = mat[r][-1]
    return x, m - len(piv)


def apply_presses(presses):
    b = [0] * (N * N)
    for r, c in presses:
        for dr, dc in OFFSETS:
            rr, cc = r + dr, c + dc
            if 0 <= rr < N and 0 <= cc < N:
                b[rr * N + cc] ^= 1
    return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html", nargs="?", help="saved challenge page")
    ap.add_argument("--bits", help="49 comma-separated bits (row-major)")
    ap.add_argument("--post", metavar="COOKIE",
                    help="session cookie; POST the clicks to /complete")
    ap.add_argument("--url",
                    default="https://pointeroverflowctf.com"
                            "/challenges/the-apparatus-invocation/")
    args = ap.parse_args()

    if args.bits:
        bits = [int(x) for x in args.bits.replace(" ", "").split(",")]
    else:
        html = open(args.html).read()
        bits = json.loads(re.search(r"initialBits = (\[[^\]]*\])", html).group(1))
    assert len(bits) == 49, f"need 49 bits, got {len(bits)}"

    print("[*] board (1 = lit):", sum(bits), "candles lit")
    for r in range(N):
        print("    " + "".join("##" if bits[r * N + c] else ".."
                               for c in range(N)))

    x, free = gauss(build_A(), bits)
    if x is None:
        sys.exit("[-] unsolvable under self+neighbours rule")
    presses = [(r, c) for r in range(N) for c in range(N) if x[r * N + c]]
    print(f"[*] nullspace dim {free}; unique solution: {len(presses)} presses")
    print("[*] press grid (X = click):")
    for r in range(N):
        print("    " + "".join("X" if x[r * N + c] else "." for c in range(N)))
    print("[*] clicks (1-based):", [(r + 1, c + 1) for r, c in presses])
    toggles = apply_presses(presses)
    assert all(b ^ t == 0 for b, t in zip(bits, toggles)), \
        "press set does not clear the board"

    if args.post:
        body = json.dumps({"clicks": [{"r": r, "c": c} for r, c in presses]})
        req = urllib.request.Request(
            args.url.rstrip("/") + "/complete", data=body.encode(),
            headers={"Content-Type": "application/json",
                     "Cookie": "session=" + args.post,
                     "Origin": "https://pointeroverflowctf.com",
                     "Referer": args.url,
                     "User-Agent": "Mozilla/5.0"}, method="POST")
        resp = json.loads(urllib.request.urlopen(req, timeout=30).read())
        print("[*] server:", resp.get("message"))
        print(f"[+] FLAG: {resp.get('flag')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
