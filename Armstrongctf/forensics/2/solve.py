#!/usr/bin/env python3
"""Recover the timestomped ADS staging payload from Chronos Anomaly."""

import argparse
import base64
import re
import struct
import zipfile
from pathlib import Path


RECORD_SIZE = 1024
ATTR_STANDARD_INFORMATION = 0x10
ATTR_FILE_NAME = 0x30
ATTR_DATA = 0x80
END_MARKER = 0xFFFFFFFF
FLAG_RE = re.compile(rb"AJCCBC\{[^}\r\n]+\}")


def le16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def le32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def le64(data: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def attributes(record: bytes):
    """Yield (type, name, resident-value) from a valid MFT FILE record."""
    offset = le16(record, 20)
    while offset + 16 <= len(record):
        attr_type = le32(record, offset)
        if attr_type == END_MARKER:
            return
        length = le32(record, offset + 4)
        if length < 16 or offset + length > len(record):
            return
        non_resident = record[offset + 8]
        name_length = record[offset + 9]
        name_offset = le16(record, offset + 10)
        name = record[offset + name_offset:offset + name_offset + name_length * 2]
        name = name.decode("utf-16le", errors="replace")
        value = None
        if not non_resident:
            value_length = le32(record, offset + 16)
            value_offset = le16(record, offset + 20)
            if value_offset + value_length <= length:
                value = record[offset + value_offset:offset + value_offset + value_length]
        yield attr_type, name, value
        offset += length


def file_name(value: bytes) -> tuple[str, int]:
    """Return the filename and MFT $FILE_NAME LastWrite FILETIME."""
    if len(value) < 66:
        raise ValueError("truncated $FILE_NAME attribute")
    name_length = value[64]
    end = 66 + name_length * 2
    if end > len(value):
        raise ValueError("invalid $FILE_NAME length")
    return value[66:end].decode("utf-16le"), le64(value, 8)


def recover(mft: bytes) -> bytes:
    for offset in range(0, len(mft) - RECORD_SIZE + 1, RECORD_SIZE):
        record = mft[offset:offset + RECORD_SIZE]
        if record[:4] != b"FILE":
            continue
        parsed = list(attributes(record))
        timestamps = [
            file_name(value)[1]
            for kind, _, value in parsed
            if kind == ATTR_FILE_NAME and value is not None
            and file_name(value)[0].lower() == "diagtrack_cache.dat"
        ]
        streams = [
            value for kind, name, value in parsed
            if kind == ATTR_DATA and name == "syspulse.dat" and value is not None
        ]
        if not timestamps or not streams:
            continue
        ciphertext = base64.b64decode(streams[0].decode("utf-8-sig"))
        key = timestamps[0].to_bytes(8, "little")
        plaintext = bytes(byte ^ key[index % 8] for index, byte in enumerate(ciphertext))
        flag = FLAG_RE.search(plaintext)
        if flag:
            return flag.group(0)
    raise ValueError("timestomped diagtrack_cache.dat:syspulse.dat staging payload not found")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=Path("chronos_anomaly.zip"))
    args = parser.parse_args()
    with zipfile.ZipFile(args.archive) as archive:
        mft_members = [name for name in archive.namelist() if name.endswith("/$MFT")]
        if len(mft_members) != 1:
            raise ValueError(f"expected exactly one $MFT member, found {mft_members}")
        flag = recover(archive.read(mft_members[0]))
    print(f"[+] FLAG: {flag.decode()}")


if __name__ == "__main__":
    main()
