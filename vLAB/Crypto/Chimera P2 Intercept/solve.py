#!/usr/bin/env python3
"""
vLAB Operation Chimera — Phase 2: Intercept (CRYPTO)
Target: 172.17.2.11:80  GET /oracle?data=<hex> -> hex(AES-ECB(prefix||data||token))

Classic byte-at-a-time ECB decryption (CBC/ECB-123-style). The oracle
encrypts `prefix || attacker_data || secret_token` under a fixed AES key
in ECB mode and returns the ciphertext hex. Block-size probing with
repeated bytes located:
  - prefix_len = 42 bytes (pads to a 16-byte boundary with 6 filler bytes)
  - secret token length = 43 bytes

For each unknown token byte, pad the attacker-controlled data so the
target byte lands as the last byte of a fixed-size ciphertext block, then
brute force all 256 byte values appended after the already-recovered
prefix of the token until the resulting block matches the oracle's block
for the "known" filler-only request — the classic ECB byte-at-a-time
attack, run entirely over the GET parameter.
"""
import urllib.request

BASE = "http://172.17.2.11/oracle?data={}"
BS = 16

PREFIX_LEN = 42
PAD = 6            # bytes needed to push prefix to a block boundary
TOKEN_LEN = 43


def oracle(hexdata):
    with urllib.request.urlopen(BASE.format(hexdata), timeout=10) as r:
        return bytes.fromhex(r.read().decode().strip())


def blocks(ct):
    return [ct[i:i + BS] for i in range(0, len(ct), BS)]


def recover():
    recovered = b""
    for i in range(TOKEN_LEN):
        known_len = len(recovered)
        filler_len = PAD + (BS - 1 - (known_len % BS))
        data = b"A" * filler_len
        target_block_idx = (PREFIX_LEN + filler_len + known_len) // BS

        ref_blocks = blocks(oracle(data.hex()))
        target_block = ref_blocks[target_block_idx]

        found = None
        for b in range(256):
            guess = data + recovered + bytes([b])
            gblocks = blocks(oracle(guess.hex()))
            if gblocks[target_block_idx] == target_block:
                found = b
                break
        if found is None:
            raise RuntimeError(f"byte {i} not recovered")
        recovered += bytes([found])
    return recovered


if __name__ == "__main__":
    flag = recover()
    print(f"[+] FLAG: {flag.decode()}")
