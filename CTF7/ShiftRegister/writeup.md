# Shift Register CRW3 — CTF7

## Category
Crypto + Misc + Pwn (3-stage chain)

## Summary
A three-stage chain exploit against the "Shift Register" legacy telemetry gateway:

1. **Stage 1 (Crypto)** — LFSR stream cipher broken via known-plaintext attack. The service encrypts a frame with a degree-64 LFSR keystream, but leaks the 105-byte frame header as known plaintext. XORing the known plaintext with the ciphertext recovers the keystream, then solving a linear system over GF(2) recovers the LFSR tap polynomial, enabling full keystream extension and decryption of the protected blob.

2. **Stage 2 (Misc/Command Injection)** — The decrypted blob reveals an HTTP diagnostics console at port 16231 that runs `ping -c 1 <host>` without sanitizing input. Injecting `; <command>` gives arbitrary command execution. Used to exfiltrate the Stage 3 binary from `/opt/diagtools/shift_console`.

3. **Stage 3 (Pwn/ret2csu)** — The `shift_console` binary (no PIE, no canary, NX, Partial RELRO) has a `vuln()` function with a 64-byte buffer and a `read(0, buf, 0x200)` call — a classic stack buffer overflow. The flag is loaded from the `FLAG` environment variable into `g_flag` (0x4040c0). The `reveal()` function calls `write(fd, buf, count)`. Using ret2csu (`__libc_csu_init` gadgets) to control all three arguments (rdi=1, rsi=g_flag, rdx=0x80), we call `reveal` to dump the flag to stdout.

## Steps
1. Connect to Stage 1, receive ciphertext and known_plaintext
2. XOR first 105 bytes to get keystream, solve 64-bit LFSR over GF(2)
3. Extend keystream to decrypt the full protected blob
4. Stage 2: POST to `/diag` with `host=;ls /opt/diagtools/` to find binary
5. Exfiltrate binary via `base64 -w0 /opt/diagtools/shift_console`
6. Analyze binary: `checksec` + disassembly reveals classic ret2csu setup
7. Build ret2csu payload: overflow → `csu_pop` → set registers → `csu_call` → `reveal(1, g_flag, 0x80)`
8. Send payload to Stage 3, flag is printed

## Reproduce
```bash
# Stage 1: Recover LFSR keystream
python3 CTF7/ShiftRegister/stage1_solve.py

# Stage 2: Command injection to get binary  
curl -X POST http://2.31.70.16:16231/diag -d 'host=;base64 -w0 /opt/diagtools/shift_console'

# Stage 3: ret2csu exploit
python3 CTF7/ShiftRegister/stage3_solve.py
```

## Flag
```
ctf7{lfsr_berlekamp_massey_cmdi_ret2csu}
```
