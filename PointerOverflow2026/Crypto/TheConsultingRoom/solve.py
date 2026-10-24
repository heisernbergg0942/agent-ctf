#!/usr/bin/env python3
"""CBC padding-oracle solver for POCTF 2026: The Consulting Room."""

import argparse
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable

import requests

URL = "https://pointeroverflowctf.com/challenges/consulting-room/oracle"
RECORD = bytes.fromhex(
    "d5b1bc865356fc957988cc0ff61173f9"
    "18cab5f9440aa993f4e82885031d3844"
    "3a093e33ec58befea36d63375beb9031"
    "422995c2df086fe7e7bbb507289be6fb"
    "9e8fff5486e4db43577685403bf15e1e"
)
BLOCK = 16
MAX_QUERIES_PER_SECOND = 15.0  # stays below the documented 1,000/minute cap


class RateLimiter:
    def __init__(self, per_second: float) -> None:
        self.interval = 1 / per_second
        self.next_at = 0.0
        self.lock = threading.Lock()

    def wait(self) -> None:
        with self.lock:
            now = time.monotonic()
            delay = max(0.0, self.next_at - now)
            self.next_at = max(now, self.next_at) + self.interval
        if delay:
            time.sleep(delay)


LIMITER = RateLimiter(MAX_QUERIES_PER_SECOND)


def oracle(token: str, record: bytes) -> bool:
    LIMITER.wait()
    response = requests.post(
        URL,
        # The legacy endpoint rejects Requests' default JSON separators.
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        data=json.dumps({"record": record.hex()}, separators=(",", ":")),
        timeout=15,
    )
    # Invalid padding deliberately has HTTP status 400, but it is still the
    # oracle's normal JSON response rather than a transport failure.
    try:
        answer = response.json().get("padding")
    except ValueError:
        response.raise_for_status()
        raise
    if answer not in {"valid", "invalid"}:
        raise RuntimeError(f"Unexpected oracle response: {response.text}")
    return answer == "valid"


def decrypt_block(
    previous: bytes,
    target: bytes,
    check: Callable[[bytes], bool],
    known_plaintext: bytes = b"",
) -> bytes:
    """Recover one CBC plaintext block by changing the preceding block."""
    intermediate = bytearray(BLOCK)
    plaintext = bytearray(BLOCK)

    for position in range(BLOCK - 1, -1, -1):
        padding = BLOCK - position
        if position < len(known_plaintext):
            plaintext[position] = known_plaintext[position]
            intermediate[position] = plaintext[position] ^ previous[position]
            continue
        crafted = bytearray(previous)
        for index in range(position + 1, BLOCK):
            crafted[index] = intermediate[index] ^ padding

        # The recovered record is expected to be an ASCII flag.  Trying only
        # printable bytes (plus possible PKCS#7 bytes) is much cheaper than
        # all 256 values at a rate-limited remote oracle.
        values = list(range(32, 127)) + list(range(1, BLOCK + 1))

        def probe_for(value: int) -> tuple[int, bool]:
            candidate = bytearray(crafted)
            candidate[position] = value ^ previous[position] ^ padding
            return value, check(bytes(candidate) + target)

        found = None
        with ThreadPoolExecutor(max_workers=16) as pool:
            futures = [pool.submit(probe_for, value) for value in values]
            for future in as_completed(futures):
                value, valid = future.result()
                if not valid:
                    continue
                candidate = bytearray(crafted)
                candidate[position] = value ^ previous[position] ^ padding
                if position == BLOCK - 1:
                    candidate[position - 1] ^= 1
                    if not check(bytes(candidate) + target):
                        continue
                found = value
                break
            for future in futures:
                future.cancel()

        if found is None:
            raise RuntimeError(f"No valid byte candidate at offset {position}")
        plaintext[position] = found
        intermediate[position] = found ^ previous[position]

    return bytes(plaintext)


def pkcs7_unpad(data: bytes) -> bytes:
    padding = data[-1]
    if not 1 <= padding <= BLOCK or data[-padding:] != bytes([padding]) * padding:
        raise ValueError("Recovered plaintext does not have valid PKCS#7 padding")
    return data[:-padding]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--token", default=os.environ.get("POCTF_TOKEN"))
    args = parser.parse_args()
    if not args.token:
        parser.error("supply --token or set POCTF_TOKEN")

    blocks = [RECORD[i : i + BLOCK] for i in range(0, len(RECORD), BLOCK)]
    if not oracle(args.token, RECORD):
        raise RuntimeError("The original encrypted record was rejected by the oracle")

    recovered = b""
    for index in range(1, len(blocks)):
        # The service requires a five-block record.  Place the pair under test
        # at its tail so that the target is the block whose PKCS#7 padding the
        # service validates; the preceding blocks are irrelevant to CBC.
        prefix = bytes(len(RECORD) - 2 * BLOCK)
        block = decrypt_block(
            blocks[index - 1],
            blocks[index],
            lambda probe: oracle(args.token, prefix + probe),
            b"POCTF{" if index == 1 else b"",
        )
        recovered += block
        print(f"[+] Recovered block {index}/{len(blocks) - 1}: {block!r}")

    message = pkcs7_unpad(recovered).decode("utf-8")
    print(f"[+] Plaintext: {message}")
    match = re.search(r"POCTF\{[^}]+\}", message)
    if match:
        print(f"[+] FLAG: {match.group(0)}")


if __name__ == "__main__":
    try:
        main()
    except requests.RequestException as error:
        sys.exit(f"[-] Oracle request failed: {error}")
