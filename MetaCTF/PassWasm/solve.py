#!/usr/bin/env python3
"""Solve script for PassWasm (MetaCTF Reverse / WebAssembly).

The login page validates a password client-side in a Rust->WASM module. The
password is `MetaCTF{<20 digits>}`. The 20 digits must satisfy a chain of
arithmetic constraints. This script solves them with z3.

Run:
  python3 solve.py            # prints the password/flag
"""

import sys

DIGITS = 20


def solve_with_z3():
    from z3 import Int, Solver, sat
    d = [Int(f"d{i}") for i in range(DIGITS)]
    s = Solver()
    for x in d:
        s.add(x >= 0, x <= 9)
    (d0, d1, d2, d3, d4, d5, d6, d7, d8, d9,
     d10, d11, d12, d13, d14, d15, d16, d17, d18, d19) = d

    s.add(d9 != 0, d17 != 0, d5 != 0, d15 != 0, d19 != 0)
    s.add(d4 + d15 == 10)
    s.add(d18 * d1 == 2)
    s.add(d15 == d9)          # d15 / d9 == 1
    s.add(d15 - d1 == 5)
    s.add(d5 - d17 == -1)
    s.add(d17 - d0 == 4)
    s.add(d1 * d10 == 18)
    s.add(d8 * d18 == 5)
    s.add(d13 + d8 == 14)
    s.add(d9 + d8 == 12)
    s.add(d11 * d4 == 0)
    s.add(d12 - d19 == 1)
    s.add(d9 % d17 == 7)
    s.add(d16 * d14 == 40)
    s.add(d7 - d4 == 1)
    s.add(d6 + d0 == 6)
    s.add(d4 - d6 == 1)
    s.add(d2 == d16)
    s.add(d0 % d5 == 4)
    s.add(d10 % d15 == 2)
    s.add(d19 + d18 == 3)
    s.add(d14 - d13 == -4)
    s.add(d3 * d19 == 12)

    if s.check() != sat:
        raise SystemExit("[-] unsat")
    m = s.model()
    return "".join(str(m[x].as_long()) for x in d)


def main():
    digits = solve_with_z3()
    flag = f"MetaCTF{{{digits}}}"
    print(f"[+] password digits: {digits}")
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    try:
        import z3  # noqa: F401
    except ImportError:
        print("z3-solver required: pip install z3-solver", file=sys.stderr)
        raise SystemExit(1)
    main()
