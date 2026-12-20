# last_flush — The Nightly Cleanup

## Category
PWN (heap: off-by-null → House of Einherjar → safe-linked tcache poison → stdio FILE `_fileno` hijack)

## Summary
`last_flush` is a "journal archive" service. Before any command is accepted it
demands `SEAL <hex16>`, a 64-bit number-guessing gate (80-guess budget) whose
successful guess *is* one of two per-process random secrets. `PROBE` is a
Hamming-distance oracle (`64 - popcount(secret1 ^ guess)`, 100 budget) for the
second secret. Both secrets, plus a libc pointer captured by a startup
use-after-free, form the XOR key that the program applies to everything it
reads through its summary stream — so the oracles are not decoration, they are
the decryption key.

The record ledger has three flaws that chain into code execution-adjacent
arbitrary read:

1. `REVIEW` never checks the `dropped` flag → **UAF read** (libc and heap leaks).
2. `COMPACT` frees the record, re-allocates it, copies the data back and then
   writes a NUL at `chunk + len` → **off-by-null** on the next chunk's size
   field.
3. Because the record length is exactly `chunk_size - 8`, the off-by-null lands
   on the *size* field (not `prev_size`) of the following chunk; picking a
   `0x1000`-sized neighbour (size `0x1001`) makes the null clear only
   PREV_INUSE, while the attacker already controls that neighbour's
   `prev_size` in the last 8 bytes of the record → **House of Einherjar**.

Freeing the `0x1000` chunk backward-consolidates into the still-live record B,
producing a `0x1260` unsorted chunk that overlaps B. Carving a 600-byte record
Z out of it makes Z overlap B; `DROP B` then frees Z's chunk header into
`tcache[0x260]`, and `WRITE Z 0 <fd>` poisons the safe-linked `next` pointer to
the summary `FILE` that `OPEN_SUMMARY` just `fopen`'d at a deterministic heap
address. Two `STORE`s pop the poisoned bin (the bin needs two entries so the
tcache counter stays positive), and the second one overwrites the summary
`FILE` with a fake one whose `_fileno` is the descriptor the program opened on
`/run/challenge/flag` and never used, `_flags` keeps the stdio magic without
`_IO_NO_READS`, `_lock`/`_wide_data` point inside the chunk, the vtable stays
`_IO_file_jumps`, and a pre-set `_IO_buf_base` inside a live record skips the
extra `malloc`. `REVIEW_SUMMARY` then `fread()`s the flag, XORs it with the key
we recovered, and prints it.

The service wrapper keeps two extra descriptors open, so the flag file is **not**
fd 4 on the remote: journal = 5, flag = 6, summary = 7. The solver tries
candidates and rotates on a descriptor that blocks.

## Steps
1. **Seal the gate.** `SEAL` compares a 64-bit guess against `DAT_001052e8`
   with `higher`/`lower`; binary search converges in ≤ 64 guesses (budget 80).
   The matching guess is `secret2`.
2. **Recover `secret1`.** `PROBE 0` gives the total bit weight; `PROBE 1<<i`
   then tells whether bit *i* is set (65 of 100 probes).
3. **Libc leak.** `STORE 1272 <hex>` then `DROP` frees a lone 0x500 chunk into
   the empty unsorted bin; `REVIEW` (UAF) reads its `fd` = `main_arena + 0x60`
   (`0x1d3cc0` in Debian 12 glibc 2.36-9+deb12u14), giving libc base and the
   exact `DAT_001052f8` value used in the XOR key.
4. **Heap leak.** Two adjacent 0x260 chunks are freed into tcache; the
   safe-linked `next` values (`stored = (pos>>12) ^ next`) solve the exact chunk
   addresses with a 12-bit brute force.
5. **House of Einherjar.** Record B (len 600) carries the fake chunk `fd`/`bk`
   (`fd->bk == bk->fd == B`), the fake chunk `prev_size` and `C.prev_size`;
   record C is a 0x1000 chunk. `COMPACT B` nulls C's size LSB (clearing
   PREV_INUSE), `DROP C` backward-consolidates into B and leaves a 0x1260 chunk
   in the unsorted bin that overlaps B.
6. **Overlap + tcache poison.** `STORE 600` carves Z from the merged chunk at
   B's address (Z now overlaps B). `OPEN_SUMMARY` allocates the summary `FILE`
   from the merged chunk's last-remainder (deterministic address). `DROP G`
   (an extra 0x260 record) and `DROP B` push two entries into `tcache[0x260]`;
   `WRITE Z 0 <FILE ^ (Bm>>12)>` poisons the head.
7. **Fake FILE.** `STORE 600` pops the real chunk, the next `STORE 600` pops the
   summary `FILE`; its 600-byte payload is a valid `_IO_FILE` with
   `_fileno = <flag fd>`, `_flags = 0xfbad0000`, `_lock`/`_wide_data` inside the
   chunk, `_IO_file_jumps` vtable, a pre-set `_IO_buf_base` in a live record,
   and the 0x88-byte tail shaped as the header of the record allocated right
   after the FILE chunk (keeps the top chunk intact).
8. **Read and decrypt.** `REVIEW_SUMMARY 256` `fread()`s the descriptor; the
   bytes are XORed with `DAT_001052f8 ^ secret1 ^ secret2`, so the solver
   decrypts with the recovered key.
9. **Flag.** The remote wrapper leaves fds 3/4 open, so the flag is fd 6
   (journal 5, summary 7). The solver scans candidates and skips blocking
   descriptors.

## Reproduce
```bash
# remote (verified on three fresh connections; ASLR, both per-process secrets
# and the heap base change every run)
python3 CTF-mekonglance/pwn/5/solve.py --host 47.131.225.172 --port 19702
# -> [+] FLAG: LMC{the_nightly_cleanup_flushed_too_late}

# local (uses the patched copy in extracted/ whose flag path points at
# /tmp/opencode/flag, because /run/challenge/flag is not writable here)
printf 'LMC{local_test_flag_1234}\n' > /tmp/opencode/flag
python3 CTF-mekonglance/pwn/5/solve.py --local
# -> [+] FLAG: LMC{local_test_flag_1234}
```

Notes for reproduction:
- `extracted/` holds `last_flush`, `libc.so.6`, `ld-linux-x86-64.so.2` and the
  derived `last_flush_local` (same binary, `/run/challenge/flag` replaced by
  `/tmp/opencode/flag`, identical length). `extracted/` is gitignored.
- The libc offsets used are `main_arena = 0x1d3c60` (recovered from libc's
  `DT_RELR` self-relocation `main_arena.next == &main_arena`),
  `_IO_file_jumps = 0x1d05e0`.
- `solve.py` needs no third-party modules (plain sockets + subprocess).

## Flag
`LMC{the_nightly_cleanup_flushed_too_late}`
