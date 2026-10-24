#!/usr/bin/env python3
import argparse
import ast
import itertools
import re
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction


@dataclass
class Instance:
    e: int
    n: int
    c: int


class LocalOracle:
    def __init__(self, path: str):
        self.p = subprocess.Popen(
            [sys.executable, path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=0,
        )
        banner = ""
        while banner.count("\n") < 3:
            ch = self.p.stdout.read(1)
            if not ch:
                raise RuntimeError("challenge process exited before banner")
            banner += ch
        self.instance = parse_banner(banner)

    def query(self, x: int) -> int:
        assert self.p.stdin is not None and self.p.stdout is not None
        self.p.stdin.write(f"{x}\n")
        self.p.stdin.flush()
        out = ""
        while not out.endswith("\n"):
            ch = self.p.stdout.read(1)
            if not ch:
                raise RuntimeError("challenge process exited during query")
            out += ch
        # stdout may look like "x> 12345\n" (prompt glued to the result, no
        # newline between them) since input()'s prompt isn't newline-terminated.
        digits = re.findall(r"-?\d+", out)
        if not digits:
            raise RuntimeError(f"could not parse query response: {out!r}")
        return int(digits[-1])


def parse_banner(text: str) -> Instance:
    vals = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            vals[k.strip()] = int(ast.literal_eval(v.strip()))
    return Instance(vals["e"], vals["n"], vals["c"])


def read_instance(path: str) -> Instance:
    text = open(path, "r", encoding="utf-8").read()
    return parse_banner(text)


def shifted_weights(inst: Instance, oracle, count: int) -> list[int]:
    weights = []
    two_e = pow(2, inst.e, inst.n)
    x = inst.c
    for _ in range(count):
        weights.append(oracle.query(x))
        x = (x * two_e) % inst.n
    return weights


def recover_candidates(inst: Instance, weights: list[int], max_errors: int):
    """Recover candidates from the one-sided shift signal.

    For y_i = 2^i*m mod n, if y_i < n/2 then bit_count(y_{i+1}) == bit_count(y_i).
    Therefore a changed weight proves a wrap bit of 1 in the binary expansion of
    m/n. Equal weights are ambiguous: they normally mean 0, but can hide a wrap.
    This enumerates a bounded number of hidden wraps and validates by RSA.
    """
    known = []
    ambiguous = []
    for i, (a, b) in enumerate(zip(weights, weights[1:])):
        if a != b:
            known.append(i)
        else:
            ambiguous.append(i)

    base = sum(Fraction(1, 1 << (i + 1)) for i in known)
    base_m = int(inst.n * base)

    # Early hidden wraps affect many integer bits. Try them first; late hidden
    # wraps often shift m by less than one and are naturally covered by rounding.
    search_positions = [i for i in ambiguous if i < inst.n.bit_length()]
    deltas = [(i, inst.n // (1 << (i + 1))) for i in search_positions]
    deltas = [(i, d) for i, d in deltas if d]

    checked = 0
    for r in range(max_errors + 1):
        for combo in itertools.combinations(deltas, r):
            m = base_m + sum(d for _, d in combo)
            for cand in range(max(0, m - 2), min(inst.n, m + 3)):
                checked += 1
                if pow(cand, inst.e, inst.n) == inst.c:
                    yield cand, [i for i, _ in combo], checked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", default="prob.py", help="run a local prob.py oracle")
    ap.add_argument("--banner", help="file containing e/n/c banner from remote")
    ap.add_argument("--queries", type=int, default=2100)
    ap.add_argument("--max-errors", type=int, default=4)
    args = ap.parse_args()

    if args.banner:
        raise SystemExit("--banner parsing is implemented, but a live oracle transport is still needed")

    oracle = LocalOracle(args.local)
    inst = oracle.instance
    print(f"[+] e = {inst.e}")
    print(f"[+] n bits = {inst.n.bit_length()}")
    print(f"[+] c = {inst.c}")
    weights = shifted_weights(inst, oracle, args.queries)
    print(f"[+] collected {len(weights)} shifted-popcount samples")

    for m, hidden, checked in recover_candidates(inst, weights, args.max_errors):
        print(f"[+] recovered m = {m}")
        print(f"[+] hidden equal-wrap positions = {hidden}")
        print(f"[+] checked candidates = {checked}")
        print("[+] send this m to the service to receive the flag")
        return

    print(f"[-] no candidate found with <= {args.max_errors} hidden equal-wraps")
    print("[-] rerun with a higher --max-errors, or use the collected trace for a stronger noisy-bit recovery")


if __name__ == "__main__":
    main()
