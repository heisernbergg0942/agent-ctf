#!/usr/bin/env python3
"""Offline evidence extraction and verification for Res Impossibilis.
Never executes the recovered malware or contacts its infrastructure.
"""
import argparse
import hashlib
import json
import mmap
from pathlib import Path
import struct
import zipfile
import zlib

ROOT = Path(__file__).resolve().parent
GUID = b'fde0ecad-4cc1-47d0-b691-faaa00a9095c'
EMAIL = 'orbitjacklane@gmail.com'
IMAGE_MD5 = '730f0c0eadc0edb118e4fdc6fbee892e'  # visually transcribed, not the PNG file hash
KEYS = (0x670e8462, 0x306591b4, 0x8372919d)

def varint(data, pos):
    value = shift = 0
    while True:
        byte = data[pos]; pos += 1
        value |= (byte & 127) << shift
        if byte < 128: return value, pos
        shift += 7
        if shift > 70: raise ValueError('invalid varint')

def fields(data):
    pos = 0; result = {}
    while pos < len(data):
        tag, pos = varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if not number: raise ValueError('invalid protobuf tag')
        if wire == 0: value, pos = varint(data, pos)
        elif wire == 2:
            length, pos = varint(data, pos)
            value = data[pos:pos+length]; pos += length
            if len(value) != length: raise ValueError('truncated field')
        elif wire in (1, 5):
            length = 8 if wire == 1 else 4
            value = data[pos:pos+length]; pos += length
        else: raise ValueError('unsupported wire type')
        result[number] = value
    return result

def download_evidence(memory):
    # Early intact LevelDB records. Each DownloadInfo starts with a GUID field.
    records = []; start = 0
    while True:
        offset = memory.find(b'\x0a\x24' + GUID, start, 0x3000000)
        if offset < 0: break
        start = offset + 2
        pos = offset
        # Parse exactly the first four fields of DownloadInfo (guid/id/ukm/info).
        try:
            outer = {}
            for _ in range(4):
                tag, pos = varint(memory, pos)
                if tag & 7 == 0: value, pos = varint(memory, pos)
                elif tag & 7 == 2:
                    length, pos = varint(memory, pos)
                    value = memory[pos:pos+length]; pos += length
                else: raise ValueError()
                outer[tag >> 3] = value
            inner = fields(outer[4])
            if b'sys_audit_collector' not in inner.get(14, b''): continue
            digest = inner.get(19, b'')
            if len(digest) != 32: continue
            records.append({'offset': hex(offset), 'sha256': digest.hex(),
                            'total_bytes': inner[10], 'received_bytes': inner[15],
                            'state': inner.get(21), 'guid': GUID.decode()})
        except (ValueError, KeyError, IndexError): continue
    assert records and len({r['sha256'] for r in records}) == 1
    assert all(r['total_bytes'] == r['received_bytes'] == 23360 for r in records)
    return records

def decrypt_keys(encrypted):
    table = []
    for i in range(256):
        t = i
        for _ in range(8): t = (t >> 1) ^ (0xedb88320 if t & 1 else 0)
        table.append(t)
    a, b, c = KEYS; out = bytearray()
    for byte in encrypted:
        t = c | 2; byte ^= ((t * (t ^ 1)) >> 8) & 255
        out.append(byte)
        a = (a >> 8) ^ table[(a ^ byte) & 255]
        b = ((b + (a & 255)) * 134775813 + 1) & 0xffffffff
        c = (c >> 8) ^ table[(c ^ (b >> 24)) & 255]
    return bytes(out[12:])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--password', help='candidate to verify against all intact ZIP entries')
    args = parser.parse_args()
    out = ROOT / 'extracted'; out.mkdir(exist_ok=True)
    with (ROOT / 'mem.dmp').open('rb') as f:
        memory = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        records = download_evidence(memory)
        email_offset = memory.find(EMAIL.encode('utf-16le'))
        assert email_offset >= 0
        report = {'email': EMAIL, 'email_utf16_offset': hex(email_offset),
                  'collector_download_records': records, 'image_visible_md5': IMAGE_MD5,
                  'zip_internal_keys': [f'{x:08x}' for x in KEYS]}
        memory.close()
    image = (ROOT / 'procdump/vault_img.png').read_bytes()
    heap = (ROOT / 'procdump/pid.3625.vma.0x60e000-0x841000.dmp').read_bytes()
    image_offset = heap.find(image); assert image_offset >= 0
    report['image_heap_offset'] = hex(image_offset)
    report['image_virtual_address'] = hex(0x60e000 + image_offset)
    report['image_sha256'] = hashlib.sha256(image).hexdigest()
    valid = []; damaged = []
    for path in sorted(out.glob('zipentry_*.bin')):
        blob = path.read_bytes()
        crc, size, raw_size, nl, el = struct.unpack_from('<IIIHH', blob, 14)
        name = blob[30:30+nl].decode(errors='replace')
        enc = blob[30+nl+el:]
        plain = decrypt_keys(enc)
        if len(plain) == raw_size and zlib.crc32(plain) == crc:
            valid.append(name)
            if args.password:
                trial = zipfile._ZipDecrypter(args.password.encode())(enc)[12:]
                assert trial == plain, 'candidate password failed: ' + name
        else: damaged.append(name)
    report['crc_verified_entries'] = valid
    report['fragmented_entries'] = damaged
    report['status'] = 'verified locally' if args.password else 'partial: original archive password unresolved'
    (out / 'verified_evidence.json').write_text(json.dumps(report, indent=2) + '\n')
    print('[+] Email:', EMAIL)
    print('[+] Collector SHA-256:', records[0]['sha256'])
    print('[+] Image visible MD5:', IMAGE_MD5)
    print('[+] ZIP entries with verified CRC:', len(valid))
    if args.password:
        assert valid
        print('[+] FLAG: cscv2026{' + '_'.join([EMAIL, records[0]['sha256'], args.password, IMAGE_MD5]) + '}')
    else: print('[-] Flag withheld: original archive password not yet verified')

if __name__ == '__main__': main()
