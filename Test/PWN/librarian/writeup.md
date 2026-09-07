# Librarian

## Category
PWN

## Summary
The binary reads 0x100 bytes into a 0x30-byte stack buffer with no canary. NX is enabled, but PIE is disabled and helper gadgets provide `pop rdi`, so the exploit leaks `puts` from the GOT, identifies the remote libc, then returns to `system("/bin/sh")`.

## Steps
1. `checksec` showed Partial RELRO, no canary, NX enabled, and no PIE.
2. The overflow is in `main`: `read(0, rbp-0x30, 0x100)`, making the saved return address offset `0x30 + 8 = 56`.
3. Stage 1 ROP: call `puts(puts@got)` and return to `main`.
4. The leaked libc symbols matched `libc6_2.43-2ubuntu2.3_amd64.so`.
5. Stage 2 ROP: call `system("/bin/sh")`, then read `flag*`.

## Reproduce
```bash
cd /home/kali/Documents/CNCC-2026/Test/PWN
python3 solve.py --host 136.115.87.65 --port 31782
```

## Flag
LITCTF{RET-2-LIBC-Is-sUp3R-4w2S0m3!!!}
