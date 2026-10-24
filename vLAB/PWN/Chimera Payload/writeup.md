# Chimera Payload — Operation Chimera, Payload console format-string GOT overwrite

## Category
PWN

## Summary
The payload console's `main()` reads up to 8 operator "directives" and
echoes each one with `printf(buf)` — the directive buffer is passed
directly as the *format string*, with no format argument of its own, so
every directive is a format-string vulnerability. checksec shows PIE,
a stack canary, NX, and Intel CET (SHSTK/IBT) all enabled, but **no
RELRO** (no `PT_GNU_RELRO` segment despite the binary's `DT_FLAGS BIND_NOW`
tag), leaving the GOT writable. There's an unreachable `win()` that
unconditionally `fopen()`s `/root/flag.txt`, `fgets()`s it, and `printf()`s
it — no arguments or preconditions, just needs to be called. `win()`
starts with `endbr64`, so an indirect call landing there doesn't trip CET's
indirect-branch tracking.

Two directives are enough:
1. A `%p`-style read leaks a stack pointer to `main()` itself, giving the
   PIE base.
2. A `%hhn`-based format-string write (via `pwntools.fmtstr_payload`)
   overwrites `putchar`'s GOT entry with `win()`'s address. `putchar`,
   not `printf`, is the target: `win()` itself calls `printf()`/`fflush()`
   internally, so hijacking `printf`'s own GOT slot makes `win()`
   recursively call itself forever (confirmed locally — a core dump showed
   tens of thousands of nested `win()` frames before the stack blew out).
   `main()`'s very next instruction after the vulnerable `printf(buf)`
   call is `call putchar@plt`, which — now that `putchar`'s GOT entry
   points at `win()` — jumps straight into `win()` and prints the flag.

## Steps
1. Pull the binary via the shared SSH account:
   `scp student@<TARGET_IP>:/opt/payload/payload .`
2. `checksec`: PIE enabled, canary found, NX enabled, SHSTK/IBT enabled,
   **No RELRO**. `objdump -d` shows `win()` (unreferenced,
   `fopen("/root/flag.txt")` → `fgets` → `fclose` → `printf("...ARMED...\n%s")`)
   and, in `main()`'s loop, `call printf@plt` fed directly with the raw
   read() buffer — a format-string bug, not a buffer overflow (the `read()`
   call caps at 0xff bytes, well inside the 0x110-byte buffer, so there's
   no stack-smashing path; the bug is purely the missing format argument).
3. Brute-force `%N$p` offsets locally (same binary, same libc) to find a
   stack slot that reliably leaks a PIE-relative pointer: `%45$p` yields
   `pie_base + 0x13b1`, which is exactly `&main`. Also located the canary
   (ends in `0x00`) at `%63$p`, though it's unused by the final exploit
   since there's no stack-overflow path requiring it.
4. Confirmed the buffer's own first qword is vararg position **8** (sending
   `b"AAAAAAAA"` and reading back `%8$p` returns `0x4141414141414141`) —
   this is the anchor offset `fmtstr_payload` needs to place its write
   pointers.
5. First exploit attempt overwrote `printf`'s GOT entry directly. It
   "worked" in the sense that `win()` got called — but `win()`'s own
   internal `printf()`/`fflush()` calls then also redirected to `win()`,
   causing unbounded recursion and a stack-exhaustion SIGSEGV. Diagnosed
   via a local core dump (`gdb -batch -ex bt core.<pid>` showed ~58,000
   stacked `win()` frames).
6. Switched the GOT-overwrite target to `putchar` (never called from
   inside `win()`), fixing the recursion. `putchar` is called exactly once
   per iteration, right after the vulnerable `printf()`, with no other use.
7. Final exploit, 2 directives per connection:
   - `%45$p` → leak `&main`, derive PIE base, `win()` address,
     `putchar@got` address.
   - A `fmtstr_payload(8, {putchar_got: win_addr}, write_size="byte")`
     payload (120 bytes, fits the 0xff read cap) → writes `win()`'s
     address into `putchar`'s GOT slot.
   - `main()`'s own subsequent `call putchar@plt` (no 3rd directive
     needed) now executes `win()`, which reads and prints
     `/root/flag.txt`.

## Reproduce
```bash
python3 "vLAB/PWN/Chimera Payload/solve.py" 172.17.2.20 1341
# or, against the locally-pulled binary (no flag file present off-target):
python3 "vLAB/PWN/Chimera Payload/solve.py" --local ./payload
```

## Flag
`vLAB{pwn-extreme-payload_38723237205e}`
