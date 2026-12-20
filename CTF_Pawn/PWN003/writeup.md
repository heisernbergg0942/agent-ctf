# CTF Pawn PWN #003 — Notes Vault

## Category
Pwn — custom bump allocator, use-after-free, mangled-freelist poisoning, arbitrary read, GOT leak, ret2libc via function-pointer call

## Summary
`notes` (remote `169.58.126.107:5002`) is a note manager built on a hand-rolled
bump allocator. It is a PIE, full RELRO, NX, stack-canary binary but **not
stripped**, so every routine is readable. The exploitable flaw is that
`free_note()` frees the content chunk but **never clears `notes[index]`**,
leaving a dangling pointer that `view_note()`/`edit_note()` still use — a
use-after-free with both read and write.

The allocator keeps per-class freelists (sizes `0x20/0x40/0x80`) with the
`next` pointer mangled as `stored = next ^ rol(node, 13)`. The UAF write lets
us overwrite a freed chunk's mangled pointer, so two class-0 allocations
afterwards return an arbitrary address. That arbitrary write is aimed at a
`notes_storage` struct, which `view_note` invokes as a function pointer with
`rdi = struct->content` — turning a note into a controllable
read/`system()` primitive.

| Symbol / constant | Value |
|---|---|
| `[debug] build id` = `&main` | `pie + 0x1af8` |
| `notes[]` | `0x4060` |
| `notes_storage` | `0x40e0` |
| `default_formatter` | `0x1512` |
| `puts@got` | `0x3f90` |
| `class_sizes` | `0x20, 0x40, 0x80` |
| struct size | `0x18` |

`struct note { void (*fmt)(char*); char *content; size_t size; }` — `notes[i]`
points at `notes_storage + i*0x18`.

libc: Debian GLIBC 2.42-13 (same build as PWN #001/#002; the leaked base is
page-aligned and the `system` offset lands in the shell):
`puts = 0x82060`, `system = 0x54790`, `"/bin/sh" = 0x1aaea4`.

## Steps

1. **Recon.** `file`/`checksec`: PIE, NX, canary, full RELRO, not stripped.
   Read the routines `size_to_class`, `mangle`, `palloc`, `pfree`,
   `content_alloc/free`, `add_note`, `free_note`, `edit_note`, `view_note`.
   `main` prints `[debug] build id: %p` where the argument is `&main`
   (`lea rax,[rip-0x32]` → `0x1af8`), so `pie = leak - 0x1af8`.
2. **Confirm the bug.** `free_note` calls `content_free(notes[i]->content,
   notes[i]->size)` and prints `Freed.` — it never stores `NULL` into
   `notes[i]`. The note struct and its content pointer stay live.
3. **Leak a pool chunk.** `add(7, 0x20, ...)` keeps a struct to hijack later;
   `add(0, 0x20, ...)` allocates the victim; `free(0)` puts the chunk `A` on
   `freelist[0]` and writes `mangle(NULL, A) = rol(A, 13)` into it. `view(0)`
   prints 32 bytes of `A`; the first 8 are `rol(A,13)`, so
   `A = ror(leak, 13)`.
4. **Freelist poison → arbitrary write.** `edit(0, p64(target ^ rol(A,13)))`
   rewrites `A`'s mangled pointer. The next two class-0 `palloc`s pop `A`
   (setting `freelist[0] = target`) and then return `target`, whose content is
   filled by the second `add`'s `read`. Choose
   `target = notes_storage[7] = pie + 0x40e0 + 7*0x18`.
5. **Arbitrary read / libc leak.** The payload writes the forged struct
   `{default_formatter, puts@got, 0x20}`. `view(7)` calls
   `default_formatter(puts@got)`, i.e. `write(1, puts@got, 0x20)`, leaking the
   resolved `puts` → `libc = puts - 0x82060` (assert page alignment).
6. **Rewrite the struct → shell.** Poison again to overwrite struct 7 with
   `{system, libc+"/bin/sh", 0x18}`. `view(7)` then executes
   `system("/bin/sh")`.
   *Note:* after step 4's second `palloc`, `freelist[0]` holds a garbage
   pointer (`rol(target,13)`). A fresh bump `palloc` would dereference it and
   crash, so cycle 2 reuses the already-known chunk `A` (free note 1, poison
   it again) instead of allocating a new one.
7. **Read the flag.** With the shell, `cat /flag/flag.txt`.

## Reproduce
```bash
# remote (needs network to 169.58.126.107:5002)
python3 CTF_Pawn/PWN003/solve.py
# -> [+] FLAG: CTF{...}

# local (uses the bundled notes/libc.so.6/ld-linux-x86-64.so.2;
#        reads /tmp/opencode/pwn003_flag.txt as a stand-in flag)
python3 CTF_Pawn/PWN003/solve.py --local
```

The solver retries on transient read/short-read races. `notes`, `libc.so.6`
and `ld-linux-x86-64.so.2` sit next to the solver; the remote path needs none
of them.

## Flag
`CTF{0b1578aa1b39f4c6ab9a857a657ee71aKABO....!}`
