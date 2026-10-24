# Shifting Gears

## Category
Reverse

## Summary
License validator `keygen` (ELF64 PIE, stripped) on the SSH host; prompts for a 16-character key.
A `ptrace(PTRACE_TRACEME)` anti-debug check exits with "Environment error" if already traced, so the
binary must be analyzed statically and then run clean (not under a debugger).

## Steps
1. Defeat/avoid the anti-debug: `ptrace(PTRACE_TRACEME)` returns -1 when a debugger is attached,
   which the binary treats as fatal. Reverse statically instead of single-stepping.
2. Recover the key format `SG-AAAA-DDDD-CCC`: total length 16, `[3..6]` uppercase letters,
   `[8..11]` digits, `-` separators at the fixed positions.
3. Recover the checksum rule: `CCC = (sum of ASCII bytes of "AAAA-DDDD")) mod 1000`.
4. Pick `ABCD` / `1234` → ASCII sum 513 → key `SG-ABCD-1234-513`.
5. Run the binary normally (no debugger); it deobfuscates its success path and prints the flag.

## Reproduce
```bash
python3 vLAB/ReverseEnginner/Shifting Gears/solve.py
```

## Flag
vLAB{sh1ft3d_g34rs_cr4ck3d}
