# Covid-19

## Category
Forensics (FlagYard, insane, by Flagyard) — network + memory

## Summary
`chall.zip` ships three artifacts: `output.pcap` (33k packets), `powershell.DMP`
and `svchosts.DMP`. The capture contains a C2 beacon (`192.168.1.53` →
`192.168.1.54:9090`) speaking JSON-over-HTTP with AES-256-CBC encryption and
HMAC-SHA256 authentication. The beacon process is `svchosts.exe` (note the
trailing *s*), whose minidump is handed to us — that is where the keys live.

The key exchange is two-tier:

1. The **checkin** message (frame 4126) is encrypted with a hard-coded *stager*
   key that sits in the config blob of the dumped process, and its plaintext is
   the agent's RSA-2048 public key.
2. The server's reply (frame 4356) is a 256-byte RSA blob — the **session AES
   key**, wrapped with that public key. Everything afterwards uses the session
   key.

Instead of recovering the RSA private key and unwrapping (the author's own
route — see the restored screenshot), the session key is recovered **directly
from beacon memory**: slide a 32-byte window over `svchosts.DMP` and keep the
window whose `HMAC-SHA256(key, ciphertext)` reproduces the `HMAC` field of a
post-checkin message. A false positive requires a 2⁻²⁵⁶ collision.

With both keys, all 40 C2 messages decrypt. The operator ran AMSI bypass,
directory listings, `mimikatz`, a process listing and a screenshot tool. The
flag comes back twice — once base64-encoded in an `echo` task (frame 27841) and
once in clear (frame 31495) — and the two agree.

## Steps
1. **Triage the capture.** Protocol hierarchy shows TLS, HTTP and a small
   SOAP/UPnP channel. The interesting one is a 10 MB TCP conversation,
   `192.168.1.53:50209 ↔ 192.168.1.54:9090`:

   ```
   GET  /en-us/index.html   (IIS 7.5 banner, "Hello World!" page)
   POST /en-us/index.html   body: i=<md5>&data=<base64 JSON>
   ```

2. **Recognise the message format.** Every `data=` blob is
   `{"GUID","Type","Meta","IV","EncryptedMessage","HMAC"}` — AES-CBC with a
   per-message IV, authenticated by `HMAC-SHA256(key, ciphertext)` (verified
   against the checkin).

3. **Recover the stager key** from `svchosts.DMP`. The config blob holds it as a
   base64 literal, stored UTF-16LE in the .NET heap:
   `qEki6xiI6vHxAnwgsnhA4zwQZr/GrzMa6OAeIWky5BQ=`.

4. **Decrypt the checkin** (frame 4126) → `<RSAKeyValue>` with the agent's
   modulus. The server reply (frame 4356) decrypts to exactly **256 bytes** of
   RSA ciphertext — the wrapped session key.

5. **Recover the session key from memory.** Take the first message that the
   stager key does *not* verify (frame 4417) and brute-force its 32-byte HMAC
   key across the dump:

   ```
   for off in range(len(dump) - 32):
       if HMAC-SHA256(dump[off:off+32], ct) == mac:
           -> session key at 0xaad837
   ```

   Result: `4ab9e27bfd2c612f4d38b0f58ae2e1b9c5b8dcc27b8939972f98123411dfe14c`.

6. **Decrypt all 40 messages** and read the operator's tasking. Two messages
   carry the flag; a third (frame 32419, 318 KB) carries a base64 PNG that is
   restored as evidence.

## Reproduce
```bash
cd FLAG_YARD/Covid19
unzip -o "chall (1).zip" -d extracted/
python3 solve.py            # ~20 s: scans the 114 MB dump for the session key
```

Expected tail:
```
[+] stager key : a84922eb1888eaf1f1027c20b27840e33c1066bfc6af331ae8e01e216932e414
[+] checkin    : <RSAKeyValue><Modulus>u6IjdUE+4w8xVUDjbT7ypv3GAyoHr7YZ1leU8x...
[+] session key: 4ab9e27bfd2c612f4d38b0f58ae2e1b9c5b8dcc27b8939972f98123411dfe14c  (dump offset 0xaad837)
[*] decrypted 40/40 messages
    frame 27841: FlagY{00d02ed1af60207ae9320b55a1551b3a}
    frame 31495: FlagY{00d02ed1af60207ae9320b55a1551b3a}
[+] FLAG: FlagY{00d02ed1af60207ae9320b55a1551b3a}
```

## Flag
`FlagY{00d02ed1af60207ae9320b55a1551b3a}`

Verification: the value is produced by two independent decryptions — a
base64-encoded `echo` output and a plaintext `flag` output — and both decrypt
under a key that is validated by HMAC before use.

## Artefacts
- `extracted/decrypted.json` — all 40 messages in clear
- `extracted/exfil_screenshot.png` — 1920×1080 PNG exfiltrated in frame 32419;
  it is the challenge author's own terminal running
  `extract_privatekey.py -i svchosts.DMP -m <modulus>`, confirming the intended
  RSA-private-key route through the same dump.

## Notes
- `powershell.DMP` is the stager process and is not needed: the beacon's config,
  the checkin and the session key all live in `svchosts.DMP`.
- The beacon is *pulling* ~10 MB from the C2 (tasking payloads), while the
  operator-facing task outputs travel agent → server, including the 318 KB
  screenshot.
