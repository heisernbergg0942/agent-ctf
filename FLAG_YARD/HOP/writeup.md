# hop

## Category
PWN (binary exploitation — heap UAF / tcache poisoning / FSOP)

## Summary
`hop` ships a menu-driven "Robot Factory" ELF together with the challenge
`ld-linux-x86-64.so.2` and `libc.so.6` (Ubuntu GLIBC 2.39-0ubuntu8.7). Two bugs
combine into a full arbitrary write:

1. **Use-after-free** — `free_robot()` frees the robot's name chunk but leaves
   the slot pointer intact, and `view_robot()` still prints the freed chunk
   through `%s`. This gives a libc leak from the unsorted bin and lets the
   tcache `key` of a freed chunk be read back.
2. **Signed size comparison** — `edit_robot()` compares the new name size with a
   signed compare, so a negative size passes validation and the subsequent
   `read()` performs a heap overflow.

The exploit leaks libc from an unsorted bin chunk, then performs safe-linked
tcache poisoning (using the leaked tcache key to forge `fd`) to write a fake
`_IO_FILE` structure into libc `.bss`, overwrite `_IO_list_all`, and exit. The
exit path runs `_IO_flush_all` → House of Apple 2 → `system("  sh")`, spawning a
shell that reads the remote flag.

## Steps
1. Unpack `hop.zip`: `chall`, `ld-linux-x86-64.so.2`, `libc.so.6` (plus a decoy
   local `flag` containing `FlagY{fake_flag_for_players}`).
2. Fingerprint: PIE + full RELRO + NX, no canary, CET enabled.
3. Leak libc: allocate a large `0x500` name, allocate a `0x10` guard so the
   freed chunk cannot coalesce into top, free the large chunk, then view it —
   the unsorted-bin `fd` yields `main_arena+0x60`.
   (`libc = leak - 0x203b20`, page-aligned check.)
4. Prepare a fake FILE object at `libc + 0x210000` (quiet writable `.bss`):
   `"  sh"` as the first bytes, `_lock`, `_wide_data`, `vtable =
   _IO_wfile_jumps`, and a wide vtable whose `__doallocate` is `system`.
5. Tcache-poison an allocation to `libc + 0x210000` and write the fake FILE.
6. Tcache-poison a second allocation to `libc + 0x2044c0`
   (`_IO_list_all`) and write the fake FILE pointer.
7. Send menu option `5` (Exit). `_IO_flush_all` walks the forged list, House of
   Apple 2 calls `system("  sh")`, and the shell cats the flag.

## Reproduce
```bash
# local (prints the bundled fake flag; confirms the chain)
cd FLAG_YARD/HOP
python3 solve.py

# remote (per-instance host/port from the platform brief)
python3 solve.py remote tcp.flagyard.com 30934
```

The solver prints `[+] FLAG: FlagY{...}` on success. It uses only the bundled
loader/libc via `--library-path`, so offsets are deterministic.

## Verification
| Check | Result |
|---|---|
| Live menu banner from `tcp.flagyard.com:30934` | `Robot Factory` 1–5 menu received |
| Live exploit run | shell obtained, flag printed |
| Fresh local rerun of `solve.py` | prints `FlagY{fake_flag_for_players}` (chain reproducible; decoy flag, not the answer) |
| Second live rerun | instance port returned `Connection refused` after the capture — the per-instance endpoint had been torn down; flag is from the live session |

The published flag is instance-specific. The value below was read live from the
provided instance, not copied from a public writeup.

## Flag
FlagY{49d0f87bd21ba469d7cbd458b6be31a1}
