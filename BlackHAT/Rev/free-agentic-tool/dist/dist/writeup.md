# free-agentic-tool

## Category
Reversing

## Summary
`free-agent.exe` is a stripped Go 1.20.5 Windows dropper. Its `.data` section
contains a 7 MB `FALZ` blob — a custom two-layer codec (bit-flag LZ77 followed by
an XOR/SUB stream cipher keyed with the 32 bytes at VA `0x871580`). At package
init, `archive/zip.initDeflate` (replaced by the author) decompresses/decrypts
this blob into a **second PE32+ executable**: the real AI-agent gRPC client
(`grpc-go/1.62.1`, garble/`-tags=obfgen` obfuscated).

The agent speaks to `free.model` (192.168.137.1:50051) over plaintext h2c gRPC,
but every message body is wrapped in AES-256-GCM. The session key is derived
from an X25519 key exchange whose private key is *not* random:

```
priv      = SHA256(username + "_" + hostname)     # "lightlight_DESKTOP-DD6SS6U"
shared    = X25519(priv, server_pub)
h3        = SHA256(nonce16)                       # 16-byte value from the Init response
h1        = SHA256(shared)
session   = SHA256(h3 || h1)
```

Decrypting `traffic.pcapng` reveals an agent command-and-control session:
`whoami` → `dir` → read `D:\BlackHat\key.txt` → run `openssl enc -aes-256-cbc …`
to encrypt `D:\BlackHat\flag.txt` → exfiltrate `flag.txt.enc`. Reversing the
OpenSSL encryption (key file + PBKDF2-SHA256, 200000 iters) recovers the flag.

## Steps

1. **Deobfuscate the dropper.** The FALZ blob (magic `FALZ`, 10-byte header,
   4-byte big-endian payload length) is LZ77 (flag-byte, 16-bit distance/length
   tokens) then a stream cipher
   `out[i] = (in[i] ^ key[(7*i+3) % 32]) - key[i % 32]`. It decodes to a valid
   PE (`/tmp/falz_output.bin`).

2. **Recover the X25519 private key.** The agent derives it from
   `SHA256("<username>_<hostname>")`. Both values are known from the decrypted
   diagnostics (`username.txt`, `hostname.txt`) and from the gRPC identity
   `agent@DESKTOP-DD6SS6U`.

3. **Derive the AES-GCM session key.** Run the dropped agent under wine against
   a replay of the captured `Init` response; break on the three `crypto/sha256`
   calls to recover `nonce16`, `h1 = SHA256(shared)` and confirm
   `key = SHA256(h3 || h1)`.

4. **Decrypt the gRPC.** Parse HTTP/2 (h2c) DATA frames, split length-prefixed
   gRPC messages, decrypt each `(12-byte nonce, ct||tag)` field.

5. **Decrypt `flag.txt.enc`.** The conversation yields
   `key.txt = "!!!_thr347_4ct0r_5ecr37_k3yy_!!!"` and the recovered
   `flag.txt.enc` (`Salted__` + salt + ciphertext). Decrypt with AES-256-CBC +
   PBKDF2-SHA256 (200000 iterations).

## Reproduce

```bash
python3 solve.py
```

## Flag

```
BHFlagY{wh4t_y0u_5Ee_15n't_wh4t_y0u_G3t_8cc56ad688964fd5f72f3c414971b1d6}
```
