#!/usr/bin/env python3
"""Bounded PBKDF2/AES-GCM recovery for Salted Not Cured."""

import hashlib
import itertools
import multiprocessing as mp
import os
import re
import struct
import sys
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


HERE = Path(__file__).resolve().parent
DATA = HERE / "extracted" / "player"
SALT_DOMAIN = b"CRY-04/SALTED-NOT-CURED/v1"
# PBKDF2 is intentionally CPU-expensive.  Opt in to parallel searching with,
# for example, WORKERS=4 python3 solve.py; keep ordinary runs unobtrusive.
WORKERS = int(os.environ.get("WORKERS", "1"))
STATE = None


def initialize(iterations, salt, nonce, ciphertext):
    global STATE
    STATE = iterations, salt, nonce, ciphertext


def check(candidate):
    iterations, salt, nonce, ciphertext = STATE
    key = hashlib.pbkdf2_hmac("sha256", candidate.encode(), salt, iterations, 32)
    try:
        return candidate, AESGCM(key).decrypt(nonce, ciphertext, None)
    except Exception:
        return None


def main():
    blob = (DATA / "vault.bin").read_bytes()
    assert blob[:5] == b"SNCV1"
    iterations = struct.unpack(">I", blob[5:9])[0]
    nonce_length = blob[9]
    ciphertext_length = struct.unpack(">I", blob[10:14])[0]
    nonce = blob[14 : 14 + nonce_length]
    ciphertext = blob[14 + nonce_length : 14 + nonce_length + ciphertext_length]
    assert len(ciphertext) == ciphertext_length

    audit_head = (DATA / "vault_audit.log").read_text(errors="strict").splitlines()[:10]
    created = next(line.split("]", 1)[0][1:] for line in audit_head if "event=vault.created" in line)
    timestamp = int(__import__("datetime").datetime.fromisoformat(created).timestamp())
    salt = hashlib.sha256(SALT_DOMAIN + timestamp.to_bytes(8, "big") + b"|salt").digest()[:16]
    words = (DATA / "password_words.txt").read_text().split()
    assert all(re.fullmatch(r"[a-z]+", word) for word in words)

    candidates = (f"{word}{number:04d}" for word, number in itertools.product(words, range(10_000)))
    print(f"[+] testing {len(words) * 10_000} permitted passwords with {iterations} PBKDF2 rounds")
    with mp.Pool(WORKERS, initialize, (iterations, salt, nonce, ciphertext)) as pool:
        for result in pool.imap_unordered(check, candidates, chunksize=64):
            if result is None:
                continue
            password, plaintext = result
            print(f"[+] password: {password}")
            print(f"[+] plaintext: {plaintext.decode('utf-8')}")
            match = re.search(r"CREST\{[^}\r\n]+\}", plaintext.decode("utf-8"))
            if match:
                print(f"[+] FLAG: {match.group(0)}")
            return
    raise SystemExit("No AES-GCM-authenticated plaintext found")


if __name__ == "__main__":
    main()
