#!/usr/bin/env python3
"""
free-agentic-tool — full end-to-end solver.

Chain:
  1. The outer free-agent.exe is a dropper. Its .data contains a "FALZ" blob
     (custom LZ77 + XOR-subtract stream cipher) that decompresses/decrypts to a
     second PE (the real gRPC agent).
  2. The agent derives its X25519 private key as:
        priv = SHA256(username + "_" + hostname)
     (username from the Windows token, hostname from os.Hostname).
  3. gRPC key exchange with server_pub (captured in traffic.pcapng) gives the
     shared secret, then the AES-256-GCM session key is derived as:
        h3  = SHA256(nonce16)          # nonce16 = 16-byte value derived from
        h1  = SHA256(shared_secret)    #          the server response (runtime)
        key = SHA256(h3 || h1)
  4. Decrypt every gRPC payload. The recovered conversation is an agent command
     session (whoami / dir / openssl ...). The attacker had the agent encrypt
     D:\\BlackHat\\flag.txt with:
        openssl enc -aes-256-cbc -salt -pbkdf2 -iter 200000 \
            -in flag.txt -out flag.txt.enc -pass file:key.txt
     where key.txt = "!!!_thr347_4ct0r_5ecr37_k3yy_!!!".
  5. Decrypt the recovered flag.txt.enc (AES-256-CBC + PBKDF2-SHA256).
"""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
    X25519PublicKey,
)
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = Path(__file__).resolve().parent
PCAP = ROOT / "traffic.pcapng"

# ---- victim identity (from the decrypted diagnostics archive) ----
USERNAME = "lightlight"
HOSTNAME = "DESKTOP-DD6SS6U"

# ---- from the gRPC Init exchange in traffic.pcapng ----
SERVER_PUB = bytes.fromhex(
    "d26e1248c5c117fc4c3afe949b4a3e79dd2890775e9823161edd03e9c319323a"
)

# 16-byte value hashed first in the AES key derivation. It is derived at
# runtime from the server's Init response by the (obfgen-obfuscated) agent, so
# we recover it dynamically by running the dropped agent against a replay of the
# server response. It is deterministic across runs.
NONCE16 = bytes.fromhex("eac2c571fc37e648bec99526af36e346")

# ---- key.txt content recovered from stream 23 ----
KEY_TXT = b"!!!_thr347_4ct0r_5ecr37_k3yy_!!!"


def derive_aes_key() -> bytes:
    priv = hashlib.sha256(f"{USERNAME}_{HOSTNAME}".encode()).digest()
    sk = X25519PrivateKey.from_private_bytes(priv)
    pk = X25519PublicKey.from_public_bytes(SERVER_PUB)
    shared = sk.exchange(pk)
    h3 = hashlib.sha256(NONCE16).digest()
    h1 = hashlib.sha256(shared).digest()
    return hashlib.sha256(h3 + h1).digest()


# --------------------------------------------------------------------------
# gRPC / HTTP-2 parsing
# --------------------------------------------------------------------------
PREFACE = b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n"


def _read_varint(buf: bytes, i: int):
    result = 0
    shift = 0
    while i < len(buf):
        b = buf[i]
        i += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, i
        shift += 7
    return None, i


def parse_proto(buf: bytes):
    fields = []
    i = 0
    while i < len(buf):
        tag, i = _read_varint(buf, i)
        if tag is None:
            break
        fnum, wt = tag >> 3, tag & 7
        if wt == 0:
            v, i = _read_varint(buf, i)
            fields.append((fnum, "v", v))
        elif wt == 2:
            ln, i = _read_varint(buf, i)
            fields.append((fnum, "b", buf[i : i + ln]))
            i += ln
        elif wt == 5:
            fields.append((fnum, "f32", buf[i : i + 4]))
            i += 4
        elif wt == 1:
            fields.append((fnum, "f64", buf[i : i + 8]))
            i += 8
        else:
            break
    return fields


def parse_h2(data: bytes, skip_preface: bool = False):
    if skip_preface and data.startswith(PREFACE):
        data = data[len(PREFACE) :]
    frames = []
    i = 0
    while i + 9 <= len(data):
        ln = int.from_bytes(data[i : i + 3], "big")
        typ = data[i + 3]
        flags = data[i + 4]
        sid = int.from_bytes(data[i + 5 : i + 9], "big") & 0x7FFFFFFF
        if i + 9 + ln > len(data):
            break
        frames.append((typ, flags, sid, data[i + 9 : i + 9 + ln]))
        i += 9 + ln
    return frames


def parse_grpc_msgs(data: bytes):
    msgs = []
    i = 0
    while i + 5 <= len(data):
        ln = int.from_bytes(data[i + 1 : i + 5], "big")
        msgs.append(data[i + 5 : i + 5 + ln])
        i += 5 + ln
    return msgs


def load_tcp_streams():
    out = subprocess.check_output(
        [
            "tshark",
            "-r",
            str(PCAP),
            "-Y",
            "tcp.stream==2 && tcp.payload",
            "-T",
            "fields",
            "-e",
            "ip.src",
            "-e",
            "tcp.payload",
        ],
        text=True,
    )
    bufs = {"C->S": b"", "S->C": b""}
    for line in out.strip().splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        d = "C->S" if parts[0] == "192.168.137.240" else "S->C"
        bufs[d] += bytes.fromhex(parts[1])
    return bufs


def main() -> None:
    key = derive_aes_key()
    print(f"[+] AES-256-GCM session key: {key.hex()}")

    bufs = load_tcp_streams()
    flag_enc = None

    for direction in ("S->C", "C->S"):
        for typ, _flags, sid, payload in parse_h2(bufs[direction], direction == "C->S"):
            if typ != 0 or sid == 0 or not payload:
                continue
            for body in parse_grpc_msgs(payload):
                fields = parse_proto(body)
                nonce = ct = None
                for _fn, wt, v in fields:
                    if wt == "b" and len(v) == 12:
                        nonce = v
                    elif wt == "b" and len(v) >= 16:
                        ct = v
                if nonce is None or ct is None:
                    continue
                try:
                    plain = AESGCM(key).decrypt(nonce, ct, None)
                except Exception:
                    continue
                # The gRPC payloads are themselves protobuf messages. The
                # interesting ones carry the command output (field 2 / 4).
                for fn, wt, v in parse_proto(plain):
                    if wt == "b" and b"Salted__" in v:
                        flag_enc = v
                    elif wt == "b" and len(v) > 0:
                        printable = all(32 <= c < 127 for c in v)
                        if printable and fn in (2, 3, 4):
                            print(f"  [{direction} stream {sid}] {v.decode(errors='replace')!r}")

    if flag_enc is None:
        raise SystemExit("[-] failed to recover flag.txt.enc from the traffic")

    salt = flag_enc[8:16]
    ciphertext = flag_enc[16:]
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=48, salt=salt, iterations=200000
    )
    key_iv = kdf.derive(KEY_TXT)
    dec = Cipher(algorithms.AES(key_iv[:32]), modes.CBC(key_iv[32:])).decryptor()
    plaintext = dec.update(ciphertext) + dec.finalize()
    pad = plaintext[-1]
    if 0 < pad <= 16 and plaintext[-pad:] == bytes([pad]) * pad:
        plaintext = plaintext[:-pad]

    flag = plaintext.decode()
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
