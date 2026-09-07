# The Great Pivot — concise pwn notes

- Protections: Full RELRO, PIE, NX, no canary, seccomp installed. Shell is not viable; use ORW syscalls.
- Leak: `inspect` accepts shelf `-1` because it checks `id + 1 <= 0x100`; it prints a PIE function pointer at offset `0x4c2a`.
- Stage: `sign` reads an attacker-chosen length up to `0x798` into `.bss` at `PIE+0x111428`.
- Bug: `guestbook` reads a 32-bit binary length, accepts `<= 0x40`, then reads into a `0x38` stack buffer, overwriting saved RIP.
- Pivot trick: the menu command buffer can contain `guestbook\x00` followed by binary bytes. Returning to `pop r12; pop r13; pop r14; pop r15; ret` lands on a controlled qword in that command buffer, then `pop rsp; ret` pivots to the `.bss` stage.
- Exploit:
  1. Leak PIE with `inspect -1`.
  2. Stage ROP in `.bss`: `puts(read@got)` leaks libc, then call the binary line-reader to receive final ROP into high `.bss`, and pivot there.
  3. Send libc ORW chain: `open(flag.txt)`, `read(3, buf, 0x100)`, `write(1, buf, 0x100)`.

Run:

```bash
python3 exploit.py
# or remote:
HOST=host PORT=port python3 exploit.py
```

Flag:

```text
MPTC{th3_fl4g_w45_h1dd3n_1n_th3_b4ck_r00m}
```
