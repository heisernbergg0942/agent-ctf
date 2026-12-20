#!/usr/bin/env python3
"""Passively recover the BMSP containment token from the supplied capture."""

import argparse
import re
import struct
import zipfile
from pathlib import Path


MAGIC_FORMATS = {
    b"\xd4\xc3\xb2\xa1": ("<", 1_000_000),
    b"\xa1\xb2\xc3\xd4": (">", 1_000_000),
    b"\x4d\x3c\xb2\xa1": ("<", 1_000_000_000),
    b"\xa1\xb2\x3c\x4d": (">", 1_000_000_000),
}
RECORD_HEADER_SIZE = 16
PCAP_GLOBAL_HEADER_SIZE = 24
BMSP_PREFIX = b"BMSP\x13\x37"
FLAG_RE = re.compile(rb"AJCCBC\{[^}\r\n]+\}")


def classic_pcap_packets(data: bytes):
    """Yield raw packets from a classic pcap capture."""
    if len(data) < PCAP_GLOBAL_HEADER_SIZE or data[:4] not in MAGIC_FORMATS:
        raise ValueError("expected a classic pcap capture")
    endian, _ = MAGIC_FORMATS[data[:4]]
    offset = PCAP_GLOBAL_HEADER_SIZE
    frame_number = 0
    while offset + RECORD_HEADER_SIZE <= len(data):
        _, _, included_length, _ = struct.unpack_from(endian + "IIII", data, offset)
        offset += RECORD_HEADER_SIZE
        end = offset + included_length
        if end > len(data):
            raise ValueError("truncated pcap packet")
        frame_number += 1
        yield frame_number, data[offset:end]
        offset = end


def udp_payload(packet: bytes) -> tuple[int, int, bytes] | None:
    """Return UDP ports and payload from an Ethernet/IPv4 frame."""
    if len(packet) < 14:
        return None
    ether_type = struct.unpack_from(">H", packet, 12)[0]
    offset = 14
    if ether_type == 0x8100 and len(packet) >= 18:  # single VLAN tag
        ether_type = struct.unpack_from(">H", packet, 16)[0]
        offset = 18
    if ether_type != 0x0800 or len(packet) < offset + 20:
        return None
    version_ihl = packet[offset]
    if version_ihl >> 4 != 4:
        return None
    ihl = (version_ihl & 0x0F) * 4
    if ihl < 20 or len(packet) < offset + ihl + 8 or packet[offset + 9] != 17:
        return None
    udp_offset = offset + ihl
    source_port, destination_port, udp_length, _ = struct.unpack_from(">HHHH", packet, udp_offset)
    if udp_length < 8 or udp_offset + udp_length > len(packet):
        return None
    return source_port, destination_port, packet[udp_offset + 8:udp_offset + udp_length]


def recover(pcap: bytes) -> bytes:
    chunks: dict[int, bytes] = {}
    for _, frame in classic_pcap_packets(pcap):
        udp = udp_payload(frame)
        if udp is None:
            continue
        source_port, destination_port, payload = udp
        if source_port != 9200 or destination_port != 9200 or not payload.startswith(BMSP_PREFIX):
            continue
        if len(payload) < 10:
            continue
        sequence = struct.unpack_from(">H", payload, 6)[0]
        message_type, body_length = payload[8:10]
        body = payload[10:]
        if message_type != 3 or len(body) != body_length:
            continue
        previous = chunks.setdefault(sequence, body)
        if previous != body:
            raise ValueError(f"conflicting BMSP replay for sequence {sequence:#x}")
    stream = b"".join(chunks[sequence] for sequence in sorted(chunks))
    match = FLAG_RE.search(stream)
    if not match:
        raise ValueError("no AJCCBC token in valid BMSP stream")
    return match.group(0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=Path("beacon-in-the-dark.zip"))
    args = parser.parse_args()
    with zipfile.ZipFile(args.archive) as archive:
        captures = [name for name in archive.namelist() if name.endswith(".pcapng")]
        if len(captures) != 1:
            raise ValueError(f"expected exactly one capture, found {captures}")
        flag = recover(archive.read(captures[0]))
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
