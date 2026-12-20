# CTF Pawn PWN #004 — pets

## Category
Pwn — C++ virtual dispatch, custom safe-linked heap allocator, arbitrary read

## Summary
`pets` is a C++ "Pet Shelter" menu binary (PIE, full RELRO, NX, stripped) with
`Cat`, `Dog`, and abstract `Animal` classes. Removing a pet frees it but leaves
its pointer in the global pets array (UAF), and removing a note leaves its
pointer and size behind (UAF read). Pets and small notes are served by a custom
allocator with three size classes (0x20/0x40/0x80) whose free lists are
safe-linked with `next ^ rol(ptr, 7)`; larger notes go to glibc malloc.

The decisive bug is `Animal::speak` (the Animal vtable is in the vtable
whitelist):

```c
fn = *(u64 *)(this + 8) ^ 0x5f3759df2f2f2f2f;
if (fn) fn(this + 0x10);
```

`this + 8` is the 24-byte name buffer, so an object whose vptr is the
whitelisted Animal vtable performs an arbitrary call with a fully controlled
argument. The chain is:

1. PIE leak via hidden menu option `9` (prints a pet's vptr).
2. Heap leak by freeing a pet while the class-0 free list is empty: the stored
   `fd` is `rol(pet, 7)`, recoverable by rotating right.
3. Arbitrary read by poisoning the class-0 free list so the next allocation
   returns `&notes[1]`; the note content then overwrites `notes[1]` with an
   arbitrary address, and "Peek note" reads from it.
4. Point `notes[1]` at the GOT (resolved eagerly due to `BIND_NOW`) and leak
   `printf`/`write`, identifying the remote libc as Debian glibc 2.43.
5. Poke a live pet into an Animal object with `name = system ^ const` and
   `this+0x10 = "/bin/sh"`, then "Speak" → `system("/bin/sh")`.

## Steps

1. **Recon / reverse.** Ghidra headless decompile; identify menu handlers and
   vtables. Key file offsets (PIE-relative):
   - Animal vtable `0x4c60` (speak at `0x243a`), Cat `0x4cb0`, Dog `0x4c88`.
   - `puts@plt` `0x1100`, GOT `printf` `0x4f68`, notes array `0x5120`,
     class-0 free-list head `0x5070`, size thresholds `0x20/0x40/0x80`.
   - The ELF `e_entry` in the handout is an obfuscated stub that crashes when
     run; for local testing set `e_entry = 0x1130` (`_start`) in a copy.
2. **PIE leak.** Add pet 1, choose option `9`, read `vptr` →
   `base = vptr - 0x4cb0`.
3. **Heap leak.** Add pet 0, remove it (class-0 free list is empty) → stored
   `fd = rol(pet0, 7)`. Option `9` prints that qword; invert with `ror(...,7)`.
4. **Arbitrary read.** Forge `fd = (&notes[1]) ^ rol(pet0,7)` and Poke pet 0
   with it. `Add note 0` (size 0x20) pops `pet0` and sets free-list head to
   `&notes[1]`; `Add note 1` returns `&notes[1]`, so its content overwrites
   `notes[1]` with the target address. `Peek note 1` reads 0x20 bytes there.
5. **Libc.** Read GOT at `base + 0x4f68`: `printf` and `write` (the following
   `strchr`/`strncpy` entries are IFUNC-resolved, so ignore them). The remote
   is `libc6_2.43-5/6_amd64` (libc.rip):
   `printf=0x5adc0`, `write=0x106ee0`, `system=0x541b0`.
   Check `printf - 0x5adc0 == write - 0x106ee0` and page alignment.
6. **Arbitrary call.** Poke the live pet 1 with
   `p64(base+0x4c60) + p64(system ^ 0x5f3759df2f2f2f2f) + "/bin/sh\0"` padded
   to 0x20, then choose "Speak pet" on index 1.
7. **Flag.** Shell runs as `nobody`; `/entrypoint.sh` writes `$FLAG` to
   `/flag/flag.txt` (mode 444). `cat /flag/flag.txt`.

## Reproduce
```bash
cd CTF_Pawn/PWN004
python3 solve.py        # requires pwntools; prints [+] FLAG: ...
```
Requirements: `pwntools` (the helper venv used here was
`/home/tong/.venvs/pwn`). The remote libc offsets are pinned in `solve.py`;
`solve.py` retries on transient I/O and validates the GOT-derived libc base
(`printf/write` consistency + page alignment) before firing the final call.

Local validation (optional): `patch_entry.py` writes `pets_patched` with
`e_entry = 0x1130`, then `local_test.py` / `arb_read_test.py` exercise the
same primitives against the host glibc 2.43.

Evidence: `solve_run2.log` (fresh rerun; flag read explicitly between
`---FLAGFILE---` / `---ENDFLAG---`, plus `/entrypoint.sh`).

## Flag
`CTF{cd8831a9ea1fa9b3ab39da0ad921964aABIVaaaaaaaaa}`
