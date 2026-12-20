#!/usr/bin/env python3
"""Forge CREMA RESERVE 01 after the service's 4096-slip nonce cycle."""
import argparse
import json
import re
import socket
import ssl
import sys
import time
from pathlib import Path

DEFAULT_HOST = "crema-5e9a0284796c.35-240-188-210.sslip.io"
DEFAULT_PORT = 1337
TARGET = bytes.fromhex("4352454d412052455345525645203031")
MASK128 = (1 << 128) - 1


def xor_bytes(*values):
    if not values or any(len(value) != len(values[0]) for value in values):
        raise ValueError("xor_bytes needs equally sized inputs")
    result = bytearray(values[0])
    for value in values[1:]:
        for i, byte in enumerate(value):
            result[i] ^= byte
    return bytes(result)


def gmul(x, y):
    """Multiply integers encoding GF(2^128) blocks in GCM's representation."""
    z, v = 0, y & MASK128
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= v
        lsb = v & 1
        v >>= 1
        if lsb:
            v ^= 0xE1000000000000000000000000000000
    return z & MASK128


def gpow(a, exponent):
    result = 1 << 127
    while exponent:
        if exponent & 1:
            result = gmul(result, a)
        a = gmul(a, a)
        exponent >>= 1
    return result


def ginv(a):
    if not a:
        raise ZeroDivisionError("zero has no GCM-field inverse")
    return gpow(a, (1 << 128) - 2)


def as_int(value):
    return int.from_bytes(value, "big")


def recover_h_squared(c0, t0, c1, t1):
    """Recover H^2 from two one-block receipts under one effective nonce."""
    delta_c = as_int(c0) ^ as_int(c1)
    delta_t = as_int(t0) ^ as_int(t1)
    return gmul(delta_t, ginv(delta_c))


def forge_from_receipt(plaintext, receipt, target, h_squared):
    ciphertext = bytes.fromhex(receipt["ct"])
    tag = bytes.fromhex(receipt["tag"])
    delta = xor_bytes(plaintext, target)
    forged_ct = xor_bytes(ciphertext, delta)
    forged_tag_int = as_int(tag) ^ gmul(as_int(delta), h_squared)
    return forged_ct, forged_tag_int.to_bytes(16, "big")


def self_test():
    from Crypto.Cipher import AES

    key = bytes(range(16))
    nonce = bytes.fromhex("00112233445566778899aabb")
    p0, p1 = bytes(16), b"\x01" + bytes(15)
    receipts = []
    for plaintext in (p0, p1):
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ct, tag = cipher.encrypt_and_digest(plaintext)
        receipts.append({"nonce": nonce.hex(), "ct": ct.hex(), "tag": tag.hex()})
    h_squared = recover_h_squared(
        bytes.fromhex(receipts[0]["ct"]), bytes.fromhex(receipts[0]["tag"]),
        bytes.fromhex(receipts[1]["ct"]), bytes.fromhex(receipts[1]["tag"]),
    )
    forged_ct, forged_tag = forge_from_receipt(p0, receipts[0], TARGET, h_squared)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    plaintext = cipher.decrypt_and_verify(forged_ct, forged_tag)
    assert plaintext == TARGET
    expected = AES.new(key, AES.MODE_ECB).encrypt(bytes(16))
    assert gmul(as_int(expected), as_int(expected)) == h_squared
    print("[+] local AES-GCM forgery self-test passed", flush=True)


class Bar:
    def __init__(self, host, port, transcript):
        self.host = host
        self.port = port
        self.transcript = transcript
        raw = socket.create_connection((host, port), timeout=20)
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        self.sock = context.wrap_socket(raw, server_hostname=host)
        self.sock.settimeout(180)
        self.stream = self.sock.makefile("rwb", buffering=0)

    def recv(self):
        line = self.stream.readline()
        if not line:
            raise EOFError("the bar closed the connection")
        obj = json.loads(line)
        self.transcript.write("RECV " + json.dumps(obj) + "\n")
        self.transcript.flush()
        return obj

    def send(self, obj):
        self.transcript.write("SEND " + json.dumps(obj, separators=(",", ":")) + "\n")
        self.transcript.flush()
        self.stream.write(json.dumps(obj, separators=(",", ":")).encode() + b"\n")

    def close(self):
        self.sock.close()


def solve_remote(host, port, period, batch_size):
    if period < 2 or batch_size < 2:
        raise ValueError("period and batch size must be at least two")
    total = period + 2
    p0 = bytes(16)
    p1 = b"\x02" + bytes(15)
    q0 = b"\x01" + bytes(15)
    q1 = b"\x03" + bytes(15)
    slips = [bytes(16)] * total
    slips[0], slips[1], slips[period], slips[period + 1] = p0, p1, q0, q1

    started = time.monotonic()
    with open("solve_transcript.log", "w") as transcript:
        bar = Bar(host, port, transcript)
        greeting = bar.recv()
        print(f"[*] session {greeting.get('session')}; requesting {total} slips", flush=True)
        bar.send({"cmd": "help"})
        help_reply = bar.recv()
        chain_nonce = help_reply["nonce"]
        print(f"[*] budget={help_reply['left']} rate={help_reply['rate_limit']}", flush=True)

        first_two = []
        final_two = []
        position = 0
        while position < total:
            size = min(batch_size, total - position)
            request_slips = slips[position:position + size]
            bar.send({
                "cmd": "pour",
                "slips": [p.hex() for p in request_slips],
                "nonce": chain_nonce,
            })
            reply = bar.recv()
            if not reply.get("ok"):
                raise RuntimeError(f"pour failed at {position}: {reply}")
            receipts = reply["receipts"]
            for offset, receipt in enumerate(receipts):
                index = position + offset
                if index < 2:
                    first_two.append(receipt)
                if index >= period:
                    final_two.append(receipt)
            position += size
            chain_nonce = reply["next_nonce"]
            elapsed = time.monotonic() - started
            print(
                f"[*] slips={position}/{total} left={reply['left']} "
                f"waited={reply.get('waited_s')}s elapsed={elapsed:.1f}s",
                flush=True,
            )

        if len(first_two) != 2 or len(final_two) != 2:
            raise AssertionError("missing calibration receipts")
        r0, r1 = first_two
        s0, s1 = final_two
        expected_q0_ct = xor_bytes(bytes.fromhex(r0["ct"]), p0, q0)
        if expected_q0_ct.hex() != s0["ct"]:
            raise RuntimeError(
                f"no effective nonce reuse at distance {period}: "
                f"expected ct {expected_q0_ct.hex()}, got {s0['ct']}"
            )
        print(f"[+] effective keystream repeats at distance {period}", flush=True)

        h_squared = recover_h_squared(
            bytes.fromhex(r0["ct"]), bytes.fromhex(r0["tag"]),
            bytes.fromhex(s0["ct"]), bytes.fromhex(s0["tag"]),
        )
        predicted_s1_ct = xor_bytes(bytes.fromhex(r1["ct"]), p1, q1)
        predicted_s1_tag = (
            as_int(bytes.fromhex(r1["tag"])) ^ gmul(as_int(xor_bytes(p1, q1)), h_squared)
        ).to_bytes(16, "big").hex()
        if predicted_s1_ct.hex() != s1["ct"] or predicted_s1_tag != s1["tag"]:
            raise RuntimeError(
                "second repeated-nonce pair failed verification; refusing to guess a tag: "
                f"ct predicted={predicted_s1_ct.hex()} actual={s1['ct']} "
                f"tag predicted={predicted_s1_tag} actual={s1['tag']}"
            )
        print("[+] second repeated-nonce pair verifies H^2 and tag formula", flush=True)

        forged_ct, forged_tag = forge_from_receipt(q1, s1, TARGET, h_squared)
        independent_ct, independent_tag = forge_from_receipt(p1, r1, TARGET, h_squared)
        assert (forged_ct, forged_tag) == (independent_ct, independent_tag)
        print("[+] independent forgery from the earlier receipt is identical", flush=True)
        print(f"[*] forged ct={forged_ct.hex()} tag={forged_tag.hex()}", flush=True)
        evidence = {
            "session": greeting.get("session"), "period": period,
            "first_two": first_two, "final_two": final_two,
            "forged": {"nonce": s1["nonce"], "ct": forged_ct.hex(), "tag": forged_tag.hex()},
        }
        Path("solve_evidence.json").write_text(json.dumps(evidence, indent=2))

        # Usually only the latest receipt nonce is needed. The paired original is
        # an equivalent fallback if the service canonicalizes wrapped nonces.
        candidate_nonces = list(dict.fromkeys([s1["nonce"], r1["nonce"]]))
        for nonce in candidate_nonces:
            bar.send({
                "cmd": "settle", "nonce": nonce,
                "ct": forged_ct.hex(), "tag": forged_tag.hex(),
            })
            reply = bar.recv()
            print(f"[*] settle response: {json.dumps(reply)}", flush=True)
            match = re.search(r"AICA\{[^}\r\n]+\}", json.dumps(reply))
            if match:
                print(f"[+] FLAG: {match.group(0)}", flush=True)
                Path("flag.txt").write_text(match.group(0) + "\n")
                bar.close()
                return match.group(0)
        raise RuntimeError("forgery was validated offline but settlement returned no flag")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--period", type=int, default=4096)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--execute", action="store_true", help="connect to the challenge service")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if not args.self_test:
        if not args.execute:
            parser.error("use --execute for the remote solve or --self-test for local-only verification")
        flag = solve_remote(args.host, args.port, args.period, args.batch_size)
        if not flag:
            sys.exit(1)


if __name__ == "__main__":
    main()
