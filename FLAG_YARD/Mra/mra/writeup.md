# Mra

## Category
Pwn

## Summary
`chall` is a 64-bit AArch64 ELF with NX enabled, no canary, no PIE, and partial RELRO. The `fill_form` menu option leaks a stack address and then reads `0x100` bytes into a buffer located only 12 bytes before the saved frame pointer, allowing saved `x30` control. The binary includes useful AArch64 gadgets that pop `x0`, `x1`, `x2`, and `x8` from the stack and branch through `x3`, so the exploit builds a syscall ROP chain for `execve("/bin/sh", 0, 0)`.

## Steps
1. Select menu option `2` to enter `fill_form`.
2. Parse the printed stack leak: `Just a formality... address hint: %p`.
3. Overflow the third prompt, `Enter ur Last Name`, after 12 bytes to replace saved `x30`.
4. Return into the gadget sequence:
   - `0x400808`: pop `x0`, next gadget into `x3`
   - `0x400810`: pop `x1`, next gadget into `x3`
   - `0x400818`: pop `x2`, next gadget into `x3`
   - `0x400820`: pop `x8`, next gadget into `x3`
   - `0x400828`: `svc #0`
5. Set `x0` to the stack address of `/bin/sh`, `x1 = 0`, `x2 = 0`, and `x8 = 221` (`execve` on AArch64).
6. Use the spawned shell to run `cat flag`.

## Reproduce
```bash
cd FLAG_YARD/Mra/mra
python3 solve.py
```

For a remote service:

```bash
cd FLAG_YARD/Mra/mra
python3 solve.py REMOTE=1 HOST=<host> PORT=<port>
```

## Flag
FlagY{18c1d2415e1f703249c1664f212f1f91}
