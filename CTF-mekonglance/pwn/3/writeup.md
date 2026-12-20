# Spillway to Heaven — Emergency Channel

## Category
PWN (stack leak → canary + PIE, `leave;ret` pivot to `.bss`, seccomp-gate bypass via raw-syscall body, ORW)

## Summary
`spillway` is a stripped PIE x86-64 service ("SPILLWAY TO HEAVEN // EMERGENCY
CHANNEL", served by socat on `47.131.225.172:19302`). It installs a seccomp
filter that only permits `read/write/open/openat/close/exit/mmap/mprotect/
rt_sigreturn/...` — no `execve` — and exposes four commands:

| Command | Behaviour |
|---|---|
| `UPLOAD <idx> <hex>` | hex-decodes into a local 0x1000 buffer, copies it to the global *shipment* buffer at `.bss+0x4040` (bounds `idx+len <= 0x1000`) |
| `SNAPSHOT <n>` | hex-dumps `n` (clamped to 64) bytes of a **32-byte** local buffer |
| `EMERGENCY <hex>` | hex-decodes ≤48 bytes into a 0x30 global then `memcpy`s them into a **0x20 stack buffer** |
| `QUERY <mask> <val>` | popcount oracle over XORs of the four 16-bit halves of an 8-byte random key (80-query budget) |

Every raw syscall must go through a wrapper at `0x12e0`, which refuses to run
unless the random key (at `.bss+0x5048`) has been "unlocked" by the gate at
`0x1259`. The key is 8 random bytes, and `QUERY` only reveals XOR relations of
the four 16-bit words (mask must select ≥2 words), so the gate is not
solvable with the oracle alone.

The actual bugs:

1. **Stack disclosure in `SNAPSHOT`.** The handler `memset`s only `0x20` bytes
   of a `0x30`-byte frame buffer but converts up to 64 bytes to hex. Bytes
   40–47 are the stack canary, 48–55 the saved `rbp`, 56–63 the saved return
   address into `main` (`base+0x1c8c`) → canary + PIE base leak.
2. **Stack smash in `EMERGENCY`.** The decoded ≤48 bytes are `memcpy`'d into a
   0x20 stack buffer; 48 bytes exactly cover `buf(0x18) | canary(8) |
   saved_rbp(8) | saved_rip(8)`. With the leaked canary we control the saved
   `rbp` and `rip`.
3. **Gate bypass.** The wrapper's syscall body starts at `0x131b`, *after* the
   key check. It loads `rax/rdi/rsi/rdx` from `[rbp-0x18..-0x30]`, executes
   `syscall`, re-checks the canary at `[rbp-8]`, then `leave; ret`. Pointing
   `rbp` at a fake frame in `.bss` therefore gives arbitrary syscalls without
   ever unlocking the gate.
4. **Pivot into attacker memory.** The 8-byte RIP overwrite targets
   `leave; ret` (`0x1359`); the saved `rbp` we control makes `rsp` land on the
   `UPLOAD`-controlled shipment buffer, where a chain of 0x40-byte syscall
   frames performs `open/read/write`.
5. **Remote-only wrinkle.** The socat child inherits an open, *blocking* fd 3
   (`SOCAT_*` environment), so a naive `read(3, …)` after `open` hangs forever.
   The chain first `close`s fds 3–14; every subsequent `open` lands on a low fd
   and all reads are non-blocking. `/etc/hostname` was used to validate the
   primitive before reading the flag.

## Steps
1. `SNAPSHOT 64` → parse 128 hex chars: canary = bytes 40–47, saved `rbp` =
   48–55, return address = 56–63. `base = ret - 0x1c8c` (page-aligned check).
2. Build a 0xF00-byte shipment blob: pivot frame (`[0x4040]=next frame`,
   `[0x4048]=0x131b`), `write("PROBE")`, `close(3..14)`, `open()` on candidate
   flag paths, then `read(fd, rbuf, 0x100); write(1, rbuf, 0x100)` pairs for
   fds 3..14, finally `exit(0)`. Each frame at `0x4040+0x40k` holds
   `rdx/rsi/rdi/rax` at `-0x30/-0x28/-0x20/-0x18`, the leaked canary at `-0x8`,
   the next frame at `+0` and `0x131b` at `+8`.
3. `UPLOAD 0 <blob.hex()>` writes the chain into `.bss`.
4. `EMERGENCY <hex>` with `A*0x18 + canary + p64(bss+0x4040) + p64(base+0x1359)`.
   `EMERGENCY`'s epilogue `leave;ret` loads our fake `rbp`, the `leave;ret`
   gadget pivots to `.bss`, and the frames execute `open("flag.txt") →
   read(3) → write(1)`.
5. Read the flag from the socket.

## Reproduce
```bash
# remote (verified on three fresh connections; ASLR + canary change each run)
python3 CTF-mekonglance/pwn/3/solve.py --host 47.131.225.172 --port 19302
# -> [+] FLAG: LMC{the_spillway_opened_to_heaven}

# local (needs a flag.txt in the cwd)
cd CTF-mekonglance/pwn/3 && echo 'LMC{local_test}' > flag.txt
python3 solve.py --local ./spillway
```

Requires pwntools (the hexstrike venv has it:
`/home/tong/AI/hexstrike-ai/venv/bin/python`). The solver needs no libc
offsets — only the leaked canary/PIE base and the binary's fixed gadget
offsets.

## Flag
LMC{the_spillway_opened_to_heaven}
