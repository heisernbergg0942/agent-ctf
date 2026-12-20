# apsara-dance

## Category
Pwn (heap / binary exploitation) — AICACTF 2026, by BotNas

## Status
**Exploit complete and verified locally; remote flag NOT captured — the challenge
instance was already down when this solve was attempted.**

The designated endpoint
`apsara-dance-7cdf0c2703b9.35-240-188-210.sslip.io:1337` (TLS) was reachable
earlier in the session and leaked the remote libc offset (see below), but by the
time the exploit was ready the ingress returned only
`HTTP/1.1 400 Bad Request` (and the sibling forensics service on the same host
started returning `404 page not found`). The backend instance was gone, so no
`AICA{...}` flag could be read. No flag is fabricated here.

## Summary
`chal` is a 64-bit PIE, full-RELRO, NX, stack-canary binary implementing a
"troupe ledger": reserve (malloc), rehearse (read buffer), engrave (write
buffer), accent (write buffer + a NUL at `buf[size]`), retire (free), entwine
(concatenate two buffers). All `malloc` sizes are bounded to `1..0x800`.

The only memory-safety bug is in **accent**:

```c
/* FUN_00101e20 */ read(entry->buf, entry->size);
(*DAT_00105048)(entry->buf, entry->size);   /* FUN_00101350: buf[size] = 0 */
```

`entry->buf` was `malloc(entry->size)`, so `buf[size] = 0` is a **one-byte NUL
overflow**. Choosing `size ≡ 8 (mod 16)` (so `malloc_usable_size == size`) makes
the NUL land on the **size field of the following chunk**, clearing its low byte
and its `PREV_INUSE` bit.

The binary installs a seccomp filter (via `prctl`) that allows only:
`read, write, open, openat, close, fstat, newfstatat, lseek, mmap, mprotect,
munmap, brk, rt_sigreturn, exit, exit_group, writev, getpid, gettid, tgkill,
rt_sigprocmask` — i.e. no `execve`. The exploit therefore does a raw
**open/read/write** ROP chain.

## Remote libc fingerprint
A first `malloc(0x420)` was freed into the unsorted bin and re-read (the program
leaves buffers uninitialised, so `rehearse` leaks them). The leaked pointer was
`main_arena_unsorted_head`:

```
leak = 0x78de19985ac8  ->  libc_base = leak - 0x1e7ac8 = 0x78de1979e000
```

`0x1e7ac8` and the page alignment match **glibc 2.43-4 (Debian)** exactly
(local test gives the same unsorted-bin offset). So the remote runs glibc 2.43
despite the binary being built on Ubuntu 24.04. glibc 2.43 specifics used:
`TCACHE_FILL_COUNT = 16`, tcache per-bin fields are `num_slots` (remaining
capacity), and `free()` bypasses tcache only after 16 same-size frees.

## Exploit chain (verified locally on glibc 2.43)
1. **Leaks** (uninitialised buffers):
   - unsorted-bin `fd` → libc base (`-0x1e7ac8`);
   - a freed 0x40-bin tcache chunk's safe-linked `next` → heap page `heap>>12`;
   - free `a` then `y`, re-read `y->next` → exact address of `a`.
2. **House of Einherjar** with the NUL byte:
   - `a = malloc(0x38)` (fake chunk container), `b = malloc(0x208)`
     (`malloc_usable_size == 0x208`), `c = malloc(0xf8)`;
   - write a fake chunk at `a`: `size = 0x240`, `fd = bk = a`;
   - `accent(b)` writes `c->prev_size = 0x240` and NULs `c->size` LSB
     (`0x101 → 0x100`, clearing `PREV_INUSE`);
   - free 16 `0xf8` fillers to saturate the 0x100 tcache bin, then `free(c)`
     → backward consolidation with the fake chunk (self-referential `fd/bk` pass
     the unlink checks).
   - `d = malloc(0x338)` returns the merged chunk; it **overlaps** `b`.
3. **Tcache poisoning with rotating bins** (glibc 2.43 leaves a garbage
   `entries[]` head after popping an arbitrary target, so every poison uses a
   fresh size class): overwrite `b`'s size field via the overlapping `d`, free
   `b` into that bin, set
   `b->next = target ^ (b>>12)` (safe-linking), then two `malloc`s return `b`
   and `target`.
4. **Arbitrary read/write**: poison to `environ-0x18`, read the stack pointer;
   scan the stack for `libc_base + 0x29fba` (the return address inside
   `__libc_start_call_main`), and poison to `S & ~0xf` to write the ROP chain
   over main's saved return address.
5. **ORW ROP** (seccomp-safe):
   `open(path,0)` → `read(3, buf, 0x100)` → `write(1, buf, 0x100)`, using libc
   gadgets `pop rdi/rsi/rax/rdx;pop rbx;ret` and `syscall; ret`.
6. Send menu option `7`; `main` returns into the chain and prints the flag.

Local proof (with `/tmp/opencode/apsara_flag` as the path):
```
[+] Einherjar overlap OK
[+] environ = 0x7ffc553ac6b8
[+] ret slot S = 0x7ffc553ac588
[+] chain written; triggering exit
[+] output: b'The temple falls quiet.\nLOCAL-ORW-OK\n...'
```

## Key offsets (glibc 2.43-4)
| Symbol / gadget | Offset |
|---|---|
| unsorted-bin head | `0x1e7ac8` |
| `environ` | `0x1eede8` |
| `__libc_start_call_main` return | `0x29fba` |
| `pop rdi; ret` | `0x2aaf7` |
| `pop rsi; ret` | `0x29e69` |
| `pop rax; ret` | `0x43ee6` |
| `pop rdx; pop rbx; ret` | `0x91665` |
| `syscall; ret` | `0x921b2` |

## Reproduce
```bash
# local (uses the system glibc; expected to be 2.43)
printf 'LOCAL-ORW-OK\n' > /tmp/opencode/apsara_flag
python3 AICACTF2026/pwn/apsara/apsara-dance/exploit.py local

# remote (when the instance is up again)
python3 AICACTF2026/pwn/apsara/apsara-dance/exploit.py remote --path /flag
# or try --path /flag.txt
```
If the remote environment shifts the `environ → saved-RIP` distance, the solver
scans the stack for the `__libc_start_call_main` return address, so it adapts.

## Reproduce/Remote evidence
- Remote banner reached and unsorted leak taken successfully earlier in the
  session (`libc_base` page-aligned with `-0x1e7ac8`).
- Final remote probe:
  `openssl s_client -connect apsara-dance-7cdf0c2703b9.35-240-188-210.sslip.io:1337`
  → `HTTP/1.1 400 Bad Request` (ingress has no backend for the instance).

## Flag
Not solved yet — the remote challenge instance was already down when the exploit
was ready (`HTTP/1.1 400 Bad Request` from the ingress), so the real flag could
not be read. The exploit itself is complete and verified locally; the local ORW
proof printed the test string `LOCAL-ORW-OK` from a local file, not
the challenge flag.
