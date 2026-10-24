#!/usr/bin/env python3
"""Recover The Lost Epoch from its original archive; verify every GCM tag and digest.
Requires: 7z, tsk_recover (Sleuth Kit), and pycryptodome.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

from Crypto.Cipher import AES

UUID = bytes.fromhex('aabbccddeeff00112233445566778899')
BEGIN = b'<<<BELL-LABS-AUDIT-V4-ROTATION-TOKEN-BEGIN>>>'
END = b'<<<BELL-LABS-AUDIT-V4-ROTATION-TOKEN-END>>>'


def recover_token(core):
    hits = []
    for match in re.finditer(re.escape(BEGIN), core):
        offset = match.end()
        if core[offset + 32:offset + 32 + len(END)] == END:
            hits.append((offset, core[offset:offset + 32]))
    if len(hits) != 1:
        raise ValueError(f'Expected exactly one sentinel-delimited token, got {len(hits)}')
    return hits[0]


def unseal(path, epoch, role, secret):
    blob = path.read_bytes()
    magic, length = struct.unpack('<II', blob[:8])
    if magic != 0x9c704d1c or length != len(blob) - 8 or length < 28:
        raise ValueError(f'Invalid record: {path}')
    # The password is the BASENAME. The secret is the final salt component.
    salt = UUID + struct.pack('>I', epoch) + role + secret
    key = hashlib.scrypt(path.name.encode(), salt=salt, n=2**17, r=8, p=1,
                         dklen=32, maxmem=256 * 1024 * 1024)
    cipher = AES.new(key, AES.MODE_GCM, nonce=blob[8:20])
    cipher.update(struct.pack('<I', epoch))
    plaintext = cipher.decrypt_and_verify(blob[20:-16], blob[-16:])
    return json.loads(plaintext), plaintext


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact', nargs='?', type=Path, default=here / 'The_Lost_Epoch.zip',
                        help='Original ZIP archive or extracted ext2 image')
    parser.add_argument('--output', type=Path, default=here / 'extracted/verified')
    args = parser.parse_args()
    source = args.artifact.resolve()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='lost-epoch-') as temp:
        work = Path(temp)
        if zipfile.is_zipfile(source):
            with zipfile.ZipFile(source) as archive:
                packed = archive.read('The_Lost_Epoch/audit.ext2.7z')
            (work / 'audit.ext2.7z').write_bytes(packed)
            subprocess.run(['7z', 'x', '-y', str(work / 'audit.ext2.7z'), f'-o{work}'],
                           check=True, stdout=subprocess.DEVNULL)
            image = work / 'audit.ext2.img'
        else:
            image = source
        fs = work / 'fs'
        subprocess.run(['tsk_recover', '-e', str(image), str(fs)], check=True,
                       stdout=subprocess.DEVNULL)
        offset, token = recover_token((fs / 'var/lib/audit/rotation_daemon.core').read_bytes())
        print(f'[+] Recovered unique rotation token at core offset 0x{offset:x}')
        historical = fs / 'var/sealed/historical'
        manifests = list(historical.glob('epoch-*/manifest.sealed.v4'))
        if len(manifests) != 1:
            raise ValueError('Expected one recovered manifest')
        manifest_path = manifests[0]
        epoch = int(manifest_path.parent.name.split('-')[1])
        manifest, plaintext = unseal(manifest_path, epoch, b'v4:manifest', token)
        (out / 'manifest.json').write_bytes(plaintext)
        print('[+] Manifest AES-GCM tag verified')
        fragments = []
        for entry in manifest['fragment_kdf_seeds']:
            path = historical / f"epoch-{entry['epoch']:04d}" / entry['basename']
            fragment, plaintext = unseal(path, entry['epoch'], b'v4:fragment', bytes.fromhex(entry['seed']))
            if fragment['secret_id'] != manifest['secret_id'] or fragment['epoch'] != entry['epoch']:
                raise ValueError('Fragment metadata mismatch')
            if fragment['fragment_of'] != manifest['fragment_count']:
                raise ValueError('Fragment count mismatch')
            fragments.append(fragment)
            (out / (entry['basename'] + '.json')).write_bytes(plaintext)
            print(f"[+] Fragment {fragment['fragment_idx']} AES-GCM tag verified: {fragment['data']}")
        fragments.sort(key=lambda f: f['fragment_idx'])
        if [f['fragment_idx'] for f in fragments] != list(range(1, manifest['fragment_count'] + 1)):
            raise ValueError('Missing or duplicate fragment indices')
        body = ''.join(f['data'] for f in fragments)
        flag = manifest['wrap_template'].replace('<fragments-concatenated>', body)
        if re.fullmatch(r'FlagY\{[0-9a-f]{32}\}', flag) is None:
            raise ValueError('Unexpected flag format')
        digest = hashlib.sha256(flag.encode()).hexdigest()
        if manifest['digest_alg'] != 'sha256' or digest != manifest['digest']:
            raise ValueError('Final manifest digest mismatch')
        proof = {'status': 'verified solved', 'verification': '5 AES-GCM tags and manifest SHA-256',
                 'artifact_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                 'image_sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
                 'token_payload_offset': hex(offset), 'flag': flag, 'flag_sha256': digest}
        (out / 'proof.json').write_text(json.dumps(proof, indent=2) + '\n')
        (out / 'flag.txt').write_text(flag + '\n')
        print(f'[+] Final SHA-256 verified: {digest}')
        print(f'[+] FLAG: {flag}')


if __name__ == '__main__':
    main()
