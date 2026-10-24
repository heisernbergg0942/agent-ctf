#!/usr/bin/env python3
"""Reassemble the GhostWire C2 stream from ghostwire.pcapng.

This parser deliberately does not call the plaintext HTTP upload the final flag.
It emits the ordered encrypted exfil for the remaining crypto step.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path


EXPECTED_SHA256 = "63ff08aff1cbc2078012ba245d3a2f8a6f35993bfcdcbbc3eba8d5bc4c55e374"


def tcp_payloads(pcap: Path) -> list[bytes]:
    output = subprocess.check_output(
        [
            "tshark",
            "-r",
            str(pcap),
            "-Y",
            "tcp.port == 42871 && tcp.len > 0",
            "-T",
            "fields",
            "-e",
            "tcp.payload",
        ],
        text=True,
    )
    return [bytes.fromhex(line) for line in output.splitlines() if line]


def main() -> int:
    pcap = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("ghostwire.pcapng")
    digest = hashlib.sha256(pcap.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"unexpected capture SHA-256: {digest}")

    chunks: dict[int, bytes] = {}
    hello = ack = None
    duplicates: list[int] = []

    for record in tcp_payloads(pcap):
        if record[:3] != b"GW\x01":
            continue
        msg_type = record[3]
        sequence = int.from_bytes(record[4:6], "little")
        length = int.from_bytes(record[6:8], "little")
        # Byte 8 is the protocol's one-byte header check. Payload starts at 9.
        payload = record[9 : 9 + length]
        if len(payload) != length:
            raise ValueError(f"truncated record {sequence}: wanted {length}, got {len(payload)}")
        if msg_type == 1:
            hello = payload
        elif msg_type == 2:
            ack = payload
        elif msg_type == 3:
            if sequence in chunks:
                if chunks[sequence] != payload:
                    raise ValueError(f"conflicting retransmission for sequence {sequence}")
                duplicates.append(sequence)
            chunks[sequence] = payload

    if hello is None or ack is None:
        raise ValueError("missing HELLO or HELLO_ACK")

    metadata = hello[8:].decode("ascii")
    salt = hello[:8]
    ciphertext = b"".join(chunks[seq] for seq in sorted(chunks))
    visible = re.findall(rb"CSCV2026\{[^}\r\n]+\}", pcap.read_bytes())

    print(f"[+] capture SHA-256: {digest}")
    print(f"[+] HELLO metadata: {metadata}")
    print(f"[+] salt: {salt.hex()}")
    print(f"[+] HELLO_ACK nonce: {ack.hex()}")
    print(f"[+] data sequences: {', '.join(map(str, sorted(chunks)))}")
    print(f"[+] duplicate sequences removed: {', '.join(map(str, duplicates))}")
    print(f"[+] encrypted exfil: {len(ciphertext)} bytes")
    print(f"[+] encrypted exfil SHA-256: {hashlib.sha256(ciphertext).hexdigest()}")
    for candidate in visible:
        print(f"[!] unverified plaintext candidate elsewhere in capture: {candidate.decode()}")

    pcap.with_name("exfil.bin").write_bytes(ciphertext)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
