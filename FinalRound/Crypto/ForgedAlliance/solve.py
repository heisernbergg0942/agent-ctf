#!/usr/bin/env python3
"""Recover weak P-256 ECDSA keys and forge the two-signature treaty memo."""
import argparse
import hashlib
import json
import multiprocessing
import re
import socket
import sys
import threading
import time

try:
    from fpylll import BKZ, IntegerMatrix, LLL
except ImportError:
    BKZ = IntegerMatrix = LLL = None
from sympy import Matrix

P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
A = P - 3
GX = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
GY = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
G = (GX, GY)


def point_add(left, right):
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if left == right:
        slope = (3 * x1 * x1 + A) * pow(2 * y1, -1, P) % P
    else:
        slope = (y2 - y1) * pow((x2 - x1) % P, -1, P) % P
    x3 = (slope * slope - x1 - x2) % P
    return x3, (slope * (x1 - x3) - y1) % P


def scalar_mul(k, point=G):
    result = None
    while k:
        if k & 1:
            result = point_add(result, point)
        point = point_add(point, point)
        k >>= 1
    return result


def message_hash(sig):
    return int.from_bytes(hashlib.sha256(bytes.fromhex(sig["msg"])).digest(), "big") % N


def recover_key(sigs, public, bias_bits, bkz_block=0, differences=False):
    """Solve k = h/s + d*r/s (mod n), where 0 < k < n >> bias_bits."""
    bound = N >> bias_bits
    terms = []
    for sig in sigs:
        inv_s = pow(int(sig["s"]), -1, N)
        terms.append((int(sig["r"]) * inv_s % N, message_hash(sig) * inv_s % N))
    center = bound // 2
    if differences:
        # k_i = prefix + u_i: remove an unknown shared prefix before HNP.
        first_t, first_a = terms[0]
        terms = [((t - first_t) % N, (a - first_a) % N) for t, a in terms[1:]]
        center = 0
    count = len(terms)

    rows = [[0] * (count + 2) for _ in range(count + 2)]
    for i, (t, a) in enumerate(terms):
        rows[i][i] = N * N
        rows[count][i] = N * t
        rows[count + 1][i] = N * ((a - center) % N)
    rows[count][count] = bound
    rows[count + 1][count + 1] = N * bound

    try:
        if LLL is not None:
            reduced = IntegerMatrix.from_matrix(rows)
            LLL.reduction(reduced, delta=0.99)
            if bkz_block:
                BKZ.reduction(reduced, BKZ.Param(block_size=bkz_block))
            reduced_rows = [[int(reduced[i, j]) for j in range(count + 2)]
                            for i in range(count + 2)]
        else:
            # SymPy is a dependency-free but substantially slower fallback.
            reduced_rows = Matrix(rows).lll(delta=0.99).tolist()
    except Exception as error:
        print(f"[-] LLL failed for L={bias_bits}: {error}", file=sys.stderr)
        return None
    for row in reduced_rows:
        if abs(row[count + 1]) != N * bound or row[count] % bound:
            continue
        candidate = (row[count] // bound) % N
        for private in (candidate, (-candidate) % N):
            if private and scalar_mul(private) == public:
                return private
    return None


def recover_worker(job):
    signer_id, sigs, public, bias, bkz_block, differences = job
    return signer_id, recover_key(sigs, public, bias, bkz_block, differences)


class Desk:
    def __init__(self, host, port):
        self.sock = socket.create_connection((host, port), timeout=20)
        self.sock.settimeout(30)
        self.buffer = self.read_until(b"END_COUNCIL_JSON")
        found = re.search(rb"BEGIN_COUNCIL_JSON(.*?)END_COUNCIL_JSON", self.buffer, re.S)
        if not found:
            raise RuntimeError("council JSON was not present in banner")
        self.council = json.loads(found.group(1))

    def read_until(self, marker):
        while marker not in self.buffer if hasattr(self, "buffer") else True:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("service disconnected")
            self.buffer = getattr(self, "buffer", b"") + chunk
        return self.buffer

    def collect(self, each):
        ids = [entry["id"] for entry in self.council["signers"]]
        if each * len(ids) > self.council["signature_budget"]:
            raise ValueError("requested signatures exceed published budget")
        self.sock.sendall(b"".join(f"1 {sid}\n".encode() for sid in ids for _ in range(each)))
        want = each * len(ids)
        data = self.buffer
        while len(re.findall(rb'\{"left".*?\}', data)) < want:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("service disconnected while collecting")
            data += chunk
        self.buffer = data
        return [json.loads(x) for x in re.findall(rb'\{"left".*?\}', data)]

    def submit(self, first, second):
        command = "3 %d %d %d %d %d %d\n" % (first + second)
        self.sock.sendall(command.encode())
        out = b""
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            try:
                part = self.sock.recv(65536)
            except TimeoutError:
                break
            if not part:
                break
            out += part
            if b"}" in out or b"flag" in out.lower() or b"MPTC{" in out:
                break
        return out.decode("utf-8", "replace")


def sign(private, digest):
    # The recovered key is sufficient; the forge nonce may be a normal secure nonce.
    import secrets
    while True:
        nonce = secrets.randbelow(N - 1) + 1
        r = scalar_mul(nonce)[0] % N
        if r:
            s = pow(nonce, -1, N) * (digest + private * r) % N
            if s:
                return r, s


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="47.131.225.172")
    parser.add_argument("--port", type=int, default=14602)
    parser.add_argument("--per-signer", type=int, default=80)
    parser.add_argument("--biases", default="16,15,14,13,12,11,10,9,8,7,6,5,4")
    parser.add_argument("--offline", help="analyse saved JSON instead of connecting")
    parser.add_argument("--save", default="live.json")
    parser.add_argument("--workers", type=int, default=7,
                        help="parallel LLL processes (default: one per gate)")
    parser.add_argument("--bkz", type=int, default=0,
                        help="run BKZ of this block size after LLL (offline fallback)")
    parser.add_argument("--differences", action="store_true", default=True,
                        help="remove an unknown fixed nonce prefix before LLL (default)")
    args = parser.parse_args()
    biases = [int(value) for value in args.biases.split(",")]

    desk = None
    if args.offline:
        saved = json.load(open(args.offline, encoding="utf-8"))
        council, sigs = saved["council"], saved["sigs"]
    else:
        desk = Desk(args.host, args.port)
        council = desk.council
        print(f"[*] Session {council.get('session')} — collecting {args.per_signer} signatures per gate")
        sigs = desk.collect(args.per_signer)
        with open(args.save, "w", encoding="utf-8") as output:
            json.dump({"council": council, "sigs": sigs}, output)

    public_keys = {entry["id"]: (int(entry["qx"]), int(entry["qy"])) for entry in council["signers"]}
    by_gate = {signer_id: [sig for sig in sigs if sig["signer_id"] == signer_id][:args.per_signer]
               for signer_id in public_keys}
    keys = {}
    stop_ping = threading.Event()

    # The service has an idle timeout but signature collection is complete now.
    # Pings are sent only while local lattice reduction runs; they are ordinary
    # protocol traffic and do not consume the published signature budget.
    def keep_alive():
        while not stop_ping.wait(25):
            try:
                desk.sock.sendall(b"ping\n")
            except OSError:
                return

    pinger = None
    if desk is not None:
        pinger = threading.Thread(target=keep_alive, daemon=True)
        pinger.start()
    try:
        for bias in biases:
            outstanding = [sid for sid in public_keys if sid not in keys]
            if not outstanding:
                break
            print(f"[*] Testing all remaining gates for {bias}-bit top-zero nonce bias", flush=True)
            jobs = [(sid, by_gate[sid], public_keys[sid], bias, args.bkz, args.differences)
                    for sid in outstanding]
            with multiprocessing.Pool(min(args.workers, len(jobs))) as pool:
                for signer_id, private in pool.imap_unordered(recover_worker, jobs):
                    if private is not None:
                        keys[signer_id] = private
                        print(f"[+] Recovered gate {signer_id}", flush=True)
            if len(keys) >= 2:
                break
    finally:
        stop_ping.set()
        if pinger is not None:
            pinger.join(timeout=1)

    if len(keys) < 2:
        raise SystemExit("[-] Fewer than two signing keys recovered")
    if desk is None:
        print("[+] Recovered keys offline; connect with --host/--port to submit.")
        return
    digest = int.from_bytes(hashlib.sha256(bytes.fromhex(council["target_hex"])).digest(), "big") % N
    chosen = sorted(keys)[:2]
    first = (chosen[0],) + sign(keys[chosen[0]], digest)
    second = (chosen[1],) + sign(keys[chosen[1]], digest)
    response = desk.submit(first, second)
    print(response)
    match = re.search(r"(?:MPTC|LMC|flag)\{[^}]+\}", response, re.I)
    if match:
        print("[+] FLAG: " + match.group(0))


if __name__ == "__main__":
    main()
