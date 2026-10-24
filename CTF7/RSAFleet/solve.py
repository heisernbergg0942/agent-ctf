#!/usr/bin/env python3
"""
RSA Fleet Key Recovery via Shared Prime Factors

Bad entropy on cheap hardware means some RSA keys may share a prime factor.
GCD(n_i, n_j) > 1 reveals a shared prime, instantly factoring both keys.
"""

import json, hashlib, itertools
from math import gcd
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA

with open('key_fleet_dump.json') as f:
    data = json.load(f)

keys = data['keys']
whisper = bytes.fromhex(data['whisper'])
whisper_nonce = bytes.fromhex(data['whisper_nonce'])
sealed = bytes.fromhex(data['sealed'])

print(f"[*] Fleet: {data['fleet']}")
print(f"[*] Decoy flag in note: {data['note']}")
print(f"[*] Number of keys: {len(keys)}")
print(f"[*] Whisper length: {len(whisper)} bytes")
print(f"[*] Whisper nonce: {whisper_nonce.hex()}")
print(f"[*] Sealed length: {len(sealed)} bytes")
print(f"[*] Sealed prefix: {sealed[:8]}")

# Parse all moduli
moduli = {}
for key in keys:
    kid = key['key_id']
    n = int(key['n'], 16)
    e = key['e']
    moduli[kid] = (n, e)
    print(f"  {kid}: n = {n.bit_length()} bits, e = {e}")

# Check for enc_seed
enc_seed_key = None
enc_seed = None
for key in keys:
    if 'enc_seed' in key:
        enc_seed_key = key['key_id']
        enc_seed = int(key['enc_seed'], 16)
        print(f"\n[*] enc_seed found on {enc_seed_key}: {enc_seed.bit_length()} bits")

# Step 1: Find shared primes via pairwise GCD
print("\n[*] Computing pairwise GCDs...")
factored = {}  # key_id -> (p, q)

key_ids = list(moduli.keys())
for i in range(len(key_ids)):
    for j in range(i+1, len(key_ids)):
        kid_i = key_ids[i]
        kid_j = key_ids[j]
        n_i = moduli[kid_i][0]
        n_j = moduli[kid_j][0]
        
        g = gcd(n_i, n_j)
        if g > 1 and g != n_i and g != n_j:
            p_i = g
            q_i = n_i // p_i
            p_j = g
            q_j = n_j // p_j
            
            print(f"  [+] SHARED PRIME between {kid_i} and {kid_j}!")
            print(f"      shared prime p = {hex(p_i)[:40]}...")
            print(f"      {kid_i}: q = {hex(q_i)[:40]}...")
            print(f"      {kid_j}: q = {hex(q_j)[:40]}...")
            
            # Verify
            assert p_i * q_i == n_i
            assert p_j * q_j == n_j
            
            factored[kid_i] = (p_i, q_i)
            factored[kid_j] = (p_j, q_j)

print(f"\n[*] Factored {len(factored)} keys: {list(factored.keys())}")

# Step 2: Compute private keys for factored keys
private_keys = {}
for kid, (p, q) in factored.items():
    n, e = moduli[kid]
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    private_keys[kid] = (n, e, d, p, q)
    print(f"  [+] {kid}: private key computed (d = {d.bit_length()} bits)")

# Step 3: Decrypt enc_seed using fleet-09's private key
if enc_seed_key in private_keys:
    print(f"\n[*] Decrypting enc_seed with {enc_seed_key}'s private key...")
    n, e, d, p, q = private_keys[enc_seed_key]
    
    # Try raw RSA decryption first
    seed_plaintext_int = pow(enc_seed, d, n)
    seed_plaintext = seed_plaintext_int.to_bytes((seed_plaintext_int.bit_length() + 7) // 8, 'big')
    print(f"  Raw decrypted seed ({len(seed_plaintext)} bytes): {seed_plaintext[:64]}...")
    print(f"  Hex: {seed_plaintext.hex()[:128]}...")
    
    # Try to interpret as text
    try:
        seed_text = seed_plaintext.decode('utf-8', errors='replace')
        print(f"  As text: {seed_text[:200]}")
    except:
        pass
    
    # Check if it has PKCS#1 v1.5 padding (starts with 0x00 0x02)
    seed_full = seed_plaintext_int.to_bytes((n.bit_length() + 7) // 8, 'big')
    print(f"  Full padded ({len(seed_full)} bytes): {seed_full[:4].hex()}...")
    if seed_full[0:2] == b'\x00\x02':
        print(f"  [+] PKCS#1 v1.5 padding detected!")
        # Find the 0x00 separator
        sep_idx = seed_full.index(b'\x00', 2)
        payload = seed_full[sep_idx+1:]
        print(f"  Payload ({len(payload)} bytes): {payload.hex()}")
        print(f"  Payload text: {payload.decode('utf-8', errors='replace')}")
        seed_bytes = payload
    else:
        seed_bytes = seed_plaintext
    
    # The seed is likely the AES key for the whisper channel
    print(f"\n[*] Trying seed as AES key for whisper channel...")
    
    # Try various key derivations
    for key_material, label in [
        (seed_bytes, "raw seed"),
        (hashlib.sha256(seed_bytes).digest(), "SHA256(seed)"),
        (seed_bytes[:32], "first 32 bytes"),
        (seed_bytes[-32:], "last 32 bytes"),
        (hashlib.sha256(seed_plaintext).digest(), "SHA256(raw_decrypt)"),
    ]:
        if len(key_material) < 16:
            continue
        for key_len in [32, 16]:
            if len(key_material) < key_len:
                continue
            aes_key = key_material[:key_len]
            try:
                # AES-GCM
                cipher = AES.new(aes_key, AES.MODE_GCM, nonce=whisper_nonce)
                # Try with and without AAD
                for aad in [None, b'', b'KF-9', b'whisper', b'fleet-09']:
                    try:
                        cipher2 = AES.new(aes_key, AES.MODE_GCM, nonce=whisper_nonce)
                        if aad:
                            cipher2.update(aad)
                        # GCM: last 16 bytes are tag
                        ct = whisper[:-16]
                        tag = whisper[-16:]
                        pt = cipher2.decrypt_and_verify(ct, tag)
                        print(f"  [+] Whisper decrypted with {label} (key_len={key_len}, aad={aad})!")
                        print(f"  [+] Plaintext: {pt}")
                        print(f"  [+] Text: {pt.decode('utf-8', errors='replace')}")
                    except (ValueError, KeyError):
                        pass
            except Exception as e:
                pass
    
    # Also try the seed directly as 32-byte key (if it's exactly 32 bytes)
    print(f"\n  seed_bytes length: {len(seed_bytes)}")
    print(f"  seed_bytes hex: {seed_bytes.hex()}")

else:
    print(f"\n[!] {enc_seed_key} was NOT factored!")
    
    # Try all factored keys to see if they decrypt something useful
    for kid in private_keys:
        print(f"\n[*] Trying {kid}'s private key...")

# Step 4: Analyze the sealed record
print(f"\n[*] Analyzing sealed record...")
print(f"  Magic bytes: {sealed[:4]} = {sealed[:4].hex()}")
print(f"  Full hex: {sealed.hex()}")

# AP3F magic = 41503346
# After magic: 01 01 00 00 00 (version/flags?)
# Then more data
print(f"  Offset 0-3:  {sealed[0:4].hex()} = '{sealed[0:4].decode('ascii', errors='replace')}'")
print(f"  Offset 4-8:  {sealed[4:8].hex()}")
print(f"  Offset 8-12: {sealed[8:12].hex()}")

# Try treating sealed as: magic(4) + nonce(12) + ciphertext + tag(16)
sealed_magic = sealed[:4]
sealed_nonce = sealed[4:16]
sealed_ct_tag = sealed[16:]
sealed_ct = sealed_ct_tag[:-16]
sealed_tag = sealed_ct_tag[-16:]

print(f"\n  Sealed nonce: {sealed_nonce.hex()}")
print(f"  Sealed ct: {sealed_ct.hex()[:80]}...")
print(f"  Sealed tag: {sealed_tag.hex()}")

# Try decrypting sealed with the same key
if enc_seed_key in private_keys:
    for key_material, label in [
        (seed_bytes, "raw seed"),
        (hashlib.sha256(seed_bytes).digest(), "SHA256(seed)"),
        (seed_bytes[:32], "first 32 bytes"),
    ]:
        if len(key_material) < 16:
            continue
        for key_len in [32, 16]:
            if len(key_material) < key_len:
                continue
            aes_key = key_material[:key_len]
            for aad in [None, b'', b'KF-9', b'sealed', b'AP3F', sealed_magic]:
                try:
                    cipher = AES.new(aes_key, AES.MODE_GCM, nonce=sealed_nonce)
                    if aad:
                        cipher.update(aad)
                    pt = cipher.decrypt_and_verify(sealed_ct, sealed_tag)
                    print(f"\n  [+] Sealed decrypted with {label} (key_len={key_len}, aad={aad})!")
                    print(f"  [+] Plaintext: {pt}")
                    print(f"  [+] Text: {pt.decode('utf-8', errors='replace')}")
                except (ValueError, KeyError):
                    pass

# Also try with different sealed parsing
# Maybe: magic(4) + version(1) + flags(3) + nonce(12) + ct + tag
for offset in [4, 5, 6, 7, 8]:
    sealed_nonce2 = sealed[offset:offset+12]
    sealed_ct_tag2 = sealed[offset+12:]
    if len(sealed_ct_tag2) < 17:
        continue
    sealed_ct2 = sealed_ct_tag2[:-16]
    sealed_tag2 = sealed_ct_tag2[-16:]
    
    if enc_seed_key in private_keys:
        for key_material in [seed_bytes, hashlib.sha256(seed_bytes).digest()]:
            if len(key_material) < 16:
                continue
            aes_key = key_material[:32] if len(key_material) >= 32 else key_material[:16]
            for aad in [None, b'', b'KF-9', sealed[:offset]]:
                try:
                    cipher = AES.new(aes_key, AES.MODE_GCM, nonce=sealed_nonce2)
                    if aad:
                        cipher.update(aad)
                    pt = cipher.decrypt_and_verify(sealed_ct2, sealed_tag2)
                    print(f"\n  [+] Sealed decrypted with offset={offset}, aad={aad}!")
                    print(f"  [+] Text: {pt.decode('utf-8', errors='replace')}")
                except (ValueError, KeyError):
                    pass

print("\n[*] Done with initial analysis")
