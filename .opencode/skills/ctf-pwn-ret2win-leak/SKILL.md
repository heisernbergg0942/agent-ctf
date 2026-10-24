---
name: ctf-pwn-ret2win-leak
description: Use when a PWN binary has a hidden win function and a leak.
---
# Ret2Win + Leak-to-beat-PIE

Proven on: CNCC OfftheRecord, Speedrun, Claw.

## Recipe
1. `checksec`. Hunt a hidden `win()` that opens+prints `flag.txt`, and a
   primitive that leaks a code pointer (beats PIE):
   - format string: `tip %p %p %p`; find your buffer offset (`AAAA%8$p`).
   - uninitialized stack echo: pulls a pointer to main / neighboring frame.
2. Find the overflow offset to saved ret (often 72 bytes, no canary).
3. Redirect saved ret to `win()`: full `p64` when non-PIE; **partial overwrite**
   of only the low 2 bytes when win shares a high byte with an existing ret.

## Arbitrary read (flag already in memory)
If `fgets(flag.txt)` loaded it into a `.bss` buffer at startup, a format string
is enough (no write required):
```python
p.sendline(b'%8$sAAAA' + p64(pie_base + FLAG_BSS_OFF))   # read that buffer
```

## Pitfall
- A nearby routine may print a decoy flag then reject it ("No. Not that one.").
  Return to the address that actually reads `flag.txt`, not one that just
  prints a string.
