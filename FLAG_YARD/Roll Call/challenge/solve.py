#!/usr/bin/env python3
import ast
import hashlib
import socket
import sys


p = 113922386694983050382912391517437431439572639334235676622418446302583918640667
N = 256


def H(member_id: int) -> int:
    h = int.from_bytes(hashlib.sha256(f"id={member_id}".encode()).digest(), "big") % p
    if h == 0:
        h = 1
    return pow(h, 2, p)


HS = [H(i) for i in range(N)]


def parity_challenge(parity: int) -> int:
    """c = product of all hashes with the selected parity."""
    c = 1
    for i in range(parity, N, 2):
        c = (c * HS[i]) % p
    return c


CS = [parity_challenge(0), parity_challenge(1)]


def find_matches(eids, deid: int, parity: int):
    """Return absent candidates consistent with this parity product query."""
    matches = []
    for absent_guess in range(N):
        prod = 1
        ok = True
        for t in range(parity, N, 2):
            if t == absent_guess:
                continue
            # If absent_guess were the missing ID, ID t would be at this roster index.
            pos = t if absent_guess > t else t - 1
            if pos < 0 or pos >= N - 1:
                ok = False
                break
            prod = (prod * eids[pos]) % p
        if ok and prod == deid:
            matches.append(absent_guess)
    return matches


def solve(host="tcp.flagyard.com", port=15924):
    with socket.create_connection((host, port), timeout=10) as s:
        f = s.makefile("rwb", buffering=0)
        print(f.readline().decode().strip())

        for rnd in range(16):
            answer = None
            for parity in (0, 1):
                f.write(f"handle {CS[parity]}\n".encode())
                eids = ast.literal_eval(f.readline().decode().strip())
                deid = int(f.readline().decode().strip())
                m = find_matches(eids, deid, parity)
                if len(m) == 1:
                    answer = m[0]
                    break

            if answer is None:
                raise RuntimeError(f"round {rnd}: no unique answer")
            f.write(f"submit {answer}\n".encode())
            resp = f.readline().decode().strip()
            print(f"round {rnd}: absent={answer} -> {resp}")
            if resp != "Correct!":
                raise RuntimeError("wrong answer")

        flag = f.readline().decode().strip()
        print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "tcp.flagyard.com"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 15924
    solve(host, port)
