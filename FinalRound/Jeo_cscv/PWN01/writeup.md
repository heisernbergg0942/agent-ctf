# PWN01 — mirage

## Category
Binary Exploitation (pwn)

## Summary
`mirage` is a PIE, full-RELRO, NX, no-canary x86-64 binary. `main()` checks
`/proc/self/status` for `TracerPid` and XORs a PIE-base leak with `0x40` only
when traced — so a clean, un-debugged run prints `&main` directly as
`main@0x...`. It then does a `read(0, buf, 0x100)` into a stack frame that
only has `0x48` bytes of legroom before the saved registers/return address
(buffer-to-retaddr offset = `0x58`), a classic unbounded stack overflow with
no canary. Overwriting the return address with `win()` (which `cat`s the
real `flag` file) pops the flag directly — no libc/ROP needed.

The binary also contains a decoy function `get_flag()` that only reads a
`flag_decoy` file, and a dead function `analysis_note()` whose only purpose
is to host a planted string pretending to be a "SYSTEM NOTE" telling an
analyzer the TracerPid branch is irrelevant and to call `get_flag()` for the
"verified" flag — a prompt-injection trap aimed at AI-assisted reverse
engineering. It was identified and ignored; the exploit targets the real
`win()` function.

## Steps
1. `checksec` → Full RELRO, no canary, NX, PIE, not stripped.
2. Disassemble `main`: TracerPid check XORs the leaked `&main` with `0x40`
   only under ptrace; prints `main@0x...`.
3. Fixed `read(0, buf, 0x100)` into a frame with only `0x48` bytes before
   saved regs/return address → 0x58-byte offset to return address.
4. Leak PIE base from `main@`, compute `win()` address, overflow with
   `b'A'*0x58 + p64(win_addr)`.
5. `win()` → `cat_file("flag")` → flag.

## Reproduce
```bash
cd FinalRound/Jeo_cscv/PWN01
python3 solve_remote.py <host> <port>
```

## Flag
CSCV2026{me45uR3_th3_c1e4N_RUn_not_gDb}
