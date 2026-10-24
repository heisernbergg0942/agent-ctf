# IronVest

## Category
Reverse Engineering

## Summary
A Windows x64 PE with heavy anti-debugging (IsDebuggerPresent, CheckRemoteDebuggerPresent, CreateToolhelp32Snapshot process enumeration, GetThreadContext hardware breakpoint detection, IsBadReadPtr, timing checks). The flag is embedded in the `.rdata` section and "decrypted" at runtime using a XOR table that is all zeros — so the flag is just a plain string in the binary.

## Steps
1. **Run the binary** — it prints "Welcome!!" then immediately hits anti-debugging and exits with "Access denied."
2. **Disassemble** — the `main` function has a puzzle: input a number 0-255, compute `(x*13+7)^0x42`, swap nibbles, compare to `0x37`. The solution is `x=82`.
3. **Bypass anti-debugging** — patch out the `jne` instructions after the anti-debug checks (or just extract the flag statically).
4. **Extract the flag** — the flag string is at `.rdata` offset `0x35a0` (vaddr `0x1400035a0`): `FlagY{7b4e3a2c1d8f9e0a5b6c7d8e9f0a1b2c}`. The XOR "decryption" table at `0x35c8` is all zeros, so the flag is unencrypted.

## Reproduce
```bash
cd /home/kali/Documents/CTF-SanBox/FLAG_YARD/IronVest
python3 solve.py
```

## Flag
FlagY{7b4e3a2c1d8f9e0a5b6c7d8e9f0a1b2c}
