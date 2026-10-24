#!/usr/bin/env python3
"""
vLAB Operation Chimera — Phase 5: Aftermath (DFIR)
Target: 172.17.2.14

/opt/chimera/forensics_build.sh XORs the real flag with the fixed 8-byte
key a1b2c3d4e5f60718 (repeating) into /var/tmp/.chimera/arming.dat.
The agent log (/var/log/chimera-agent.log) is a decoy: its base64 "cleanup"
payload embeds only a separate HMAC-derived checkpoint token, not the flag.
"""

KEY = bytes.fromhex("a1b2c3d4e5f60718")
ARMING_HEX = (
    "d7fe82969e926171d39fa6ac91846275c49fa2b291937575c0c6ab8bddc4667d"
    "94d3fae187c0317edc"
)


def decode():
    enc = bytes.fromhex(ARMING_HEX)
    return bytes(enc[i] ^ KEY[i % len(KEY)] for i in range(len(enc)))


if __name__ == "__main__":
    flag = decode()
    print(f"[+] FLAG: {flag.decode()}")
