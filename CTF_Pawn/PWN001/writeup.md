# CTF Pawn PWN #001 — vault

## Category
Pwn — stack canary leak, ROP, seccomp-aware ORW (open/read/write)

## Summary
`vault` is a small x86-64 ELF (non-PIE, NX, stack canary) that loops asking for
a name and a message. `vuln()` reads `0x49` bytes into a `0x48`-byte stack
buffer and then `puts()` the buffer; the 73rd byte overwrites the canary's
`0x00` LSB, so `puts` leaks the remaining 7 canary bytes plus `main`'s saved
`rbp`. The second `read` is `0x100` bytes into the same buffer — a full stack
overflow.

The remote binary is **not** the supplied handout (the handout has no seccomp
and different addresses). It was reconstructed by dumping `.text`/`.rodata`
through an arbitrary-read primitive (`printf(buf)` gadget with a controlled
saved `rbp`):

| Symbol | Remote address / offset |
|---|---|
| `vuln` | `0x401453` |
| `puts@plt` | `0x401040` |
| `printf@plt` | `0x401060` |
| `read@plt` | `0x401070` |
| `pop rax ; xchg rdi, rax ; ret` | `0x4012e0` |
| `puts@got` | `0x403fc0` |
| `"/flag/flag.txt"` | `0x404060` |

`main()` builds `"/flag/flag.txt"` in `.data` and installs a **seccomp** filter
(`prctl(PR_SET_NO_NEW_PRIVS)` + `prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER)`).
Decoding the 5-instruction BPF program shows it kills only `execve` (59) and
`execveat` (322) and allows everything else. `system("/bin/sh")` is therefore
useless; the exploit uses an **ORW** chain with the supplied libc (Debian
GLIBC 2.42-13, fingerprinted by `puts` low12 `0x060` and the `main` return
address low12 `0xf75`).

Chain:
1. **Name leak** — send 73 bytes (`72*'A' + 0x41`) to clobber the canary LSB;
   parse `canary = 0x00 || leaked[1..7]` and `main_rbp` from the `puts` line.
2. **Stage 1** — message overflow → `puts(puts@got)` via the binary gadget
   `0x4012e0`, then return to `vuln` to keep the connection alive.
   `libc_base = puts@got_value - 0x82060` (must be page-aligned).
3. **Stage 2** — message overflow → libc ROP:
   `open("/flag/flag.txt", O_RDONLY)`; `read(fd, 0x404100, 0x100)`;
   `write(1, 0x404100, 0x100)`.

The wrapper leaves fds 3 and 4 occupied, so `open` returns **fd 5**; the read
is done from fd 5.

## Steps

1. **Recon.** `file`/`checksec` the handout: 64-bit non-PIE, full RELRO, NX,
   stack canary. Reconstruct `vuln()`: `read(0, buf, 0x49)` then `puts(buf)`,
   then `read(0, buf, 0x100)` then `puts("Message received.")`.
2. **Confirm the remote differs.** The remote `main` calls `vuln` with return
   address `0x4013c9` (handout `0x401301`). Remote `vuln` is `0x401453`.
3. **Arbitrary read.** The remote `0x4012a1` helper does
   `printf(buf)` with `buf = rbp-0x50`; setting the saved `rbp` to `T+0x50` and
   returning there prints the NUL-terminated string at `T`. Reading
   NUL-separated runs reconstructed the whole `.text` and `.rodata`
   (`dump_runs.py`).
4. **Recover layout.** From the disassembly: `puts@plt=0x401040`,
   `printf@plt=0x401060`, `read@plt=0x401070`, `puts@got=0x403fc0`,
   `vuln=0x401453`, gadget `0x4012e0`, and `"/flag/flag.txt"` at `0x404060`.
5. **Decode seccomp.** In `sandbox()` (`0x401186`) the BPF program is
   `LD nr; JEQ 59 → KILL; JEQ 322 → KILL; RET ALLOW`. Only execve/execveat are
   blocked.
6. **Leak libc.** Stage-1 message payload:
   `72*'B' + canary + 8*'C' + p64(0x4012e0) + p64(puts_got) + p64(puts_plt) + p64(vuln)`.
   Read 6 bytes → `libc = leak - 0x82060`.
7. **ORW.** Stage-2 message payload uses libc gadgets:
   `pop rdi;ret=base+0x2a9b7`, `pop rsi;ret=base+0x29e29`,
   `pop rdx;ret=base+0x96372`, `ret=base+0x2846b`,
   `open=base+0x106b10`, `read=base+0x1072b0`, `write=base+0x107d10`.
   Buffer `0x404100` is a writable `.bss` page (verified with a read/write echo).
8. **Read the flag.** `open` returns fd 5; `read(5, 0x404100, 0x100)` and
   `write(1, 0x404100, 0x100)` print the flag.

## Reproduce
```bash
# remote (requires network to 169.58.126.107:5000)
python3 CTF_Pawn/PWN001/solve.py
# -> [+] FLAG: CTF{...}
```
The solver retries on transient short canary leaks (when canary byte 1 is
`0x00`, the `puts` line is truncated).

Artifacts used during the solve live at `/home/tong/ctf-pawn/1/`
(`vault` handout, `libc.so.6`, `ld-linux-x86-64.so.2`, `dump_runs.py`,
`leak_mem.py`, `test_fds.py`). The provided libc matches the remote
fingerprint; the handout binary does not (remote has seccomp + extra code).

## Flag
`CTF{ee6c8e12d8a68dcd220ebe010e2cfa4b}`
