# cast_away — Export the Restricted Survey

## Category
PWN (heap: FILE-struct libc leak, safe-linked tcache poisoning, C++ object corruption → setcontext → RCE)

## Summary
`cast_away` is a C++ "survey office" export service. It exposes an unlocked
editor (`SURVEY`/`SWITCH`/`EDIT`), an export pipeline
(`PREPARE_EXPORT`/`RUN`) protected by an FNV-based integrity hash, an
`UNLOCK` number-guessing game, a `PROBE` Hamming oracle, and a heap note
ledger (`NOTE_NEW`/`NOTE_FREE`/`NOTE_WRITE`/`NOTE_READ`) that is gated behind
a redacted export.

The exploit abuses four separate design flaws:

1. **Two different random secrets.** `UNLOCK` binary-searches `DAT_80d8`
   (100-guess budget, 64 needed), but the export hash is keyed by a *separate*
   random value `DAT_80d0`. `PROBE` reports
   `64 - popcount(secret ^ guess)`, so 65 queries (weight + 64 single-bit
   probes) recover the hash secret exactly.
2. **Survey document → `.bss` write.** On `SURVEY`/`SWITCH` the 8 editable
   survey qwords (`EDIT 0..7` → object+0x08..0x40) are copied into the global
   DOC array at `PIE+0x8080`. Pointing the Export `std::string` at that array
   and recomputing the FNV1a hash (`FNV(path) ^ FNV(size) ^ FNV(word40) ^
   secret`) lets `RUN` open any readable file. A path outside
   `/srv/survey/exports` is redacted, but the redaction branch sets
   `DAT_8184 = 1`, which unlocks the note ledger — a designed gate.
3. **FILE-struct libc leak.** `fopen` mallocs `0x1d8` bytes; after `fclose`
   the chunk (0x1e0) sits in tcache and its `_IO_file_jumps` vtable at +0xd8
   is still intact. A note of size 0x1d8 pops it, and `NOTE_READ <id> 216`
   leaks libc (`_IO_file_jumps`). Heap addresses are recovered by freeing the
   three contiguous top chunks (notes 8/9/10 of a 14-note batch) and solving
   the safe-linking equations `stored = next ^ (pos >> 12)`.
4. **Type-confused Export object → RCE.** Poisoning tcache makes the next
   `NOTE_NEW` return `PIE+0x80f0`, the live Export object in `.bss`. The fake
   object is a `ucontext`: vtable → `setcontext`, `rdi = "/bin/sh"`,
   `rcx = system`. `SWITCH` performs the virtual destructor call
   (`call qword ptr [obj]`) → `setcontext` → `system("/bin/sh")`.

Target libc: Debian 12 `glibc 2.36-9+deb12u14`
(`_IO_file_jumps=0x1d05e0`, `system=0x4c490`, `setcontext=0x40fe0`,
`/bin/sh=0x197031`).

## Steps
1. **Triage.** `file`/`strings`/headless-Ghidra decompile all handlers;
   note the two `getrandom` calls (`0x80d0` hash key, `0x80d8` unlock target),
   the allowlist (`readme.txt`, `manifest.csv`, `public_sample.csv`), the
   `realpath` redaction check in `RUN`, and the note ledger array at
   `0x81a0` (freed pointers are never cleared → UAF).
2. **Lock + hash secret.** Binary-search `UNLOCK` (≤64 guesses). Recover the
   hash key with `PROBE 0` (weight) then `PROBE 1<<i` for each bit (65 probes
   of the 100 budget).
3. **PIE leak.** `SURVEY`, `SWITCH`, `PREPARE_EXPORT readme.txt`, then
   `EDIT 7 0` (counter *c*) and `EDIT 5 0` (leaks `c ^ (PIE+0x8080)`);
   `EDIT 0 0` leaks the path string heap pointer.
4. **Unlock the ledger.** Write `"/run/challenge/flag"` into survey words
   0..7, `SWITCH` (copies them to DOC), `PREPARE_EXPORT readme.txt`, then
   `EDIT 0=PIE+0x8080`, length, size 0x1000, word40 0, and the recomputed
   hash. `RUN` reads the 40-byte flag but prints the redaction message and
   sets the ledger flag.
5. **Libc + heap leak.** Allocate 14 notes of size 0x1d8 (decimal 472).
   Note 0 is the freed FILE struct: `NOTE_READ 0 216` → `_IO_file_jumps`.
   Notes 8/9/10 are contiguous top chunks; `NOTE_FREE 8/9/10` and read offset
   0 of each to get safe-linked fds; brute-force the low 12 bits to recover
   the exact chunk addresses.
6. **Tcache poison + RCE.** Write `NOTE_WRITE 10 0 (target ^ (addr10>>12))`
   with `target = PIE+0x80f0`; two `NOTE_NEW 472` calls return the real chunk
   and then the `.bss` object. Build the fake ucontext/vtable with
   `NOTE_WRITE`, then send `SWITCH` to trigger the virtual call.
7. **Flag.** The spawned shell executes
   `cat /run/challenge/flag` → `LMC{cast_to_the_wrong_type_at_the_desk}`.

## Reproduce
```bash
# remote (verified on two fresh connections; ASLR and both per-process
# secrets change every run)
python3 CTF-mekonglance/pwn/2/solve.py --host 47.131.225.172 --port 19602
# -> [+] FLAG: LMC{cast_to_the_wrong_type_at_the_desk}
```

The solver retries a fresh connection up to 3 times to absorb allocator-state
drift. To rerun fully offline: patch the 20-byte prefix
`/srv/survey/exports/` at file offset `0x5060` of a copy of the binary to a
same-length local directory, create the three allowlisted files, authorise a
redaction path that exists locally (`/etc/hostname`), and swap the libc
constants for the host libc (the DOC/hash phases are libc-independent).

Debug trace of the final remote run (info logging enabled):
```
[+] PIE base = 0x63e36b1d9000
[+] redaction: export output (40 bytes): [redacted ...]
[+] _IO_file_jumps=0x72f3bd5155e0  libc=0x72f3bd345000
[+] addr8=0x63e3a9d31e50  addr10=0x63e3a9d32210
[+] ucontext built, triggering
LMC{cast_to_the_wrong_type_at_the_desk}
```

## Flag
LMC{cast_to_the_wrong_type_at_the_desk}
