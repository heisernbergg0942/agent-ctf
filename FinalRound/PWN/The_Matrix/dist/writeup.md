# The Matrix

## Bug

`load` accepts an encrypted custom cartridge and runs it in a small VM.  The VM
has several hidden opcodes:

- `0x59`: unchecked state-relative qword read into a VM register.
- `0x2a`: qword read through a VM-register pointer.
- `0xeb`: gated unchecked state-relative qword write.
- `0xc5`: indirect call through `state+0x140`.

The first opcode leaks pointers from the VM state.  The cartridge encryption is
only a rolling XOR mask over the first byte of each 3-byte instruction, so a
valid cartridge can be encoded forward once the total length is known.

## Exploit path

1. Leak PIE with `0x59` from `state+0xf8` (`diagnose` function pointer).
2. Use the VM arbitrary-read helper to leak:
   - the random archive key at `pie+0x10f048`;
   - `printf@GOT` for libc base;
   - the global VM state pointer at `pie+0x10f050`.
3. Recompute the two values required by the `0xeb` write gate from the leaked
   archive key.
4. Use gated OOB writes to build a fake `setcontext` frame and a ROP chain in
   the VM state.
5. Overwrite the VM callback pointer (`state+0x140`) with `setcontext`, trigger
   opcode `0xc5`, and run an ORW chain to read `flag.txt`.  On remote the
   process already has fds 0-5 occupied, so `open()` returns fd 6.
6. The file content is encrypted with the cabinet archive PRF.  XORing each
   byte with the low byte of the PRF at `0x62b5(i)` decrypts the flag.

`system("/bin/sh")` is not used because the binary installs seccomp; `execve`
dies with `SIGSYS`.

## Files

- `exploit.py` supports local and remote:
  - local: `./exploit.py`
  - remote: `HOST=<host> PORT=<port> ./exploit.py REMOTE`

## Flag

MPTC{mxcsr_1f80_0r_g4m3_0v3r}
