#!/usr/bin/env python3
"""
CRYPT01 - GhostWire C2 Exfil Decryptor

Frame format (after 4-byte GW header 47 57 01 <type>):
  type 03 (data): seq(1) + frag(1) + len(2 LE) + ct(len bytes)
  
Note: ct starts at byte 4 of the frame payload (includes any byte that looks like a 'reserved' field).
"""
import hashlib
import hmac
import re
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA256, SHA1

# === Protocol constants ===
nonce8 = bytes.fromhex("1b55ee66ff778899")   # HELLO_ACK 8-byte nonce
ack_payload = bytes.fromhex("000008001b55ee66ff7788990a")
salt = bytes.fromhex("11aa22bb33cc44dd")
impl = b"IMPLANT-GW-0x7F3A"
config_str = b"IMPLANT-GW-0x7F3A|kx=aes-256-cbc|kdf=pbkdf2-sha256|iter=100000|iv=HELLO_ACK.nonce|salt=11aa22bb33cc44dd"

# === Extracted type-03 frame payloads (after GW\x01\x03 header) ===
RAW_FRAMES = [
    "fb004000a9358c89e84f5dc9036cbe2188f15b5b55f606a51cab4d06137cae3a98c04b538ff6540363d553854c2bc563c79f0f4dfad2607755e61d955232fa31d78e0769a4",
    "fc004000aec72621429768b71560ac3687b22d53cbbb120469cc3eab58608117add22a0099e2124a3deb08985a3cee629ccf3008ef93257220f44fd51e77aa318dc05863e2",
    "fd004000af877838ea12b978e4ca4fd7672cadb82767d48be968ef28e19b4bda7829e9d10964c88ddc718c61fea479f77b5e8be6280ea1e9cf66cf17dcb467b3451a88e020",
    "fd004000af877838ea12b978e4ca4fd7672cadb82767d48be968ef28e19b4bda7829e9d10964c88ddc718c61fea479f77b5e8be6280ea1e9cf66cf17dcb467b3451a88e020",
    "fe004000ac458eeca407ec6299890f893478f6911d21d4c3a606fa74e98b67a7236cfb8e70608cf69d22d14a82a939a30958b2f53d50f4a7c3768e1cd4b96dfc570d88e52d",
    "0001400053a9165023bf7aeb27449c009aac7844de91094a2d9457ee3f418c0ae5f60437e4ff580171d438ae6607d34ee59a3e3c308d7bda61d028617617c355f5ab2e478f",
    "0001400053a9165023bf7aeb27449c009aac7844de91094a2d9457ee3f418c0ae5f60437e4ff580171d438ae6607d34ee59a3e3c308d7bda61d028617617c355f5ab2e478f",
    "ff004000ad411b56308779ed2738f92e80c85f34fe912b66009649656f9b140d94cc4f14ee811b5e3087798b4b29f523d0840b578df25d7410a55f865969e575c0b30c76af",
    "01014000521fb9f49621db4f89e630af0229b8c51366c68aa85da438c9bd21bd064ad9a6503f99d4b601da6f11bef339127afd96702f89c4ae11eb7fb9d6009f326aed8630",
    "02012300325cf0b2d762fc6ca9c25f9c3b6dcca2244ae8a3c7728810dab50ef85309d2d8117cd893",
]


def parse_frame(h):
    """Parse a type-03 frame from raw hex (with 4-byte GW header)."""
    b = bytes.fromhex(h)
    payload = b[4:]
    seq = payload[0]
    frag = payload[1]
    ln = int.from_bytes(payload[2:4], "little")
    ct = payload[4:4+ln]
    return (frag, seq), ct


def dedupe_ordered(frames_hex):
    """Deduplicate frames by (frag, seq), return ordered list."""
    frames = {}
    for h in frames_hex:
        key, ct = parse_frame(h)
        if key not in frames:
            frames[key] = ct
    ordered = sorted(frames.keys())
    return frames, ordered


def derive_iv(nonce, salt, method="doubled"):
    """Derive 16-byte IV from nonce."""
    if method == "doubled":
        return nonce + nonce
    elif method == "zeropad_tail":
        return nonce + b"\x00"*8
    elif method == "zeropad_head":
        return b"\x00"*8 + nonce
    elif method == "md5":
        return hashlib.md5(nonce).digest()
    elif method == "sha256_16":
        return hashlib.sha256(nonce).digest()[:16]
    elif method == "sha1_16":
        return hashlib.sha1(nonce).digest()[:16]
    elif method == "literal_pad":
        return b"HELLO_ACK.nonce\x00"
    elif method == "literal_md5":
        return hashlib.md5(b"HELLO_ACK.nonce").digest()
    elif method == "literal_sha256":
        return hashlib.sha256(b"HELLO_ACK.nonce").digest()[:16]
    else:
        return nonce + nonce


def try_decrypt(passphrase, iv_method="doubled"):
    """Try to decrypt all frames with given passphrase and IV method."""
    key = PBKDF2(passphrase, salt, dkLen=32, count=100000, hmac_hash_module=SHA256)
    iv = derive_iv(nonce8, salt, iv_method)
    
    frames, ordered = dedupe_ordered(RAW_FRAMES)
    pt_all = b""
    for k in ordered:
        ct = frames[k]
        if len(ct) % 16 != 0:
            ct = ct + b"\x00" * (16 - len(ct) % 16)
        c = AES.new(key, AES.MODE_CBC, iv)
        pt_all += c.decrypt(ct)
    return pt_all


def brute_force():
    """Try various passphrase/IV combinations."""
    passphrases = [
        impl, config_str, salt, nonce8,
        b"GhostWire", b"ghostwire", b"GHOSTWIRE",
        b"HELLO_ACK.nonce", b"HELLO_ACK", b"nonce",
        b"IMPLANT", b"IMPLANT-GW",
        b"CRYPT01", b"ghostwire-c2", b"ghostwire-implant",
        b"185.220.101.47:42871", b"0x7F3A", b"7F3A",
        b"aes-256-cbc", b"pbkdf2-sha256", b"100000",
        impl + nonce8, nonce8 + impl,
        impl + salt, salt + impl,
        impl + nonce8 + salt,
        hashlib.sha256(impl).digest(),
        hashlib.md5(impl).digest(),
        hmac.new(impl, nonce8, hashlib.sha256).digest(),
        hmac.new(nonce8, impl, hashlib.sha256).digest(),
    ]
    
    iv_methods = ["doubled", "zeropad_tail", "zeropad_head", "md5", "sha256_16", "sha1_16", "literal_pad", "literal_md5", "literal_sha256"]
    
    for pp in passphrases:
        for iv_method in iv_methods:
            pt = try_decrypt(pp, iv_method)
            if b"CSCV2026" in pt:
                m = re.search(rb"CSCV2026\{[^}]*\}", pt)
                if m:
                    return m.group().decode(), pp, iv_method, pt
    return None, None, None, None


if __name__ == "__main__":
    print("=" * 60)
    print("CRYPT01 - GhostWire C2 Exfil Decryptor")
    print("=" * 60)
    
    flag, pp, iv_method, pt = brute_force()
    
    if flag:
        print(f"\n[+] FLAG: {flag}")
        print(f"[+] Passphrase: {pp}")
        print(f"[+] IV method: {iv_method}")
        print(f"[+] Plaintext: {pt[:120]}")
    else:
        print("\n[!] Flag not found with tested combinations.")
        print("[!] The correct passphrase or IV derivation method was not found.")
        print("[!] Further analysis needed.")
    
    print("\n" + "=" * 60)
