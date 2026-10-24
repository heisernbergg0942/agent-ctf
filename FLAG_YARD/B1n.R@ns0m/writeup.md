# B1n.R@ns0m

## Category
Reverse Engineering (FlagYard / SAFCSP, medium)

## Summary
`chall.zip` ships `B1n.R@ans0m.exe` (PE32+ x64, MSVC C++, 36 KB) and an already
"encrypted" file `secretinfo.EX` (254 bytes of decimal numbers separated by
`??`). The binary is the **encryptor** half of the ransomware: it reads
`secretinfo.txt`, and for each character at 1-based index `i` it computes a
decimal number from the character's set-bit positions and writes
`str(N * i) + "??"`.

Ghidra decompilation of `FUN_140001290` shows the whole scheme in one loop:

```c
uVar10 = *local_1d0;                     // plaintext byte
// pack bit b into byte b, & 0x0101..  -> a 0/1 string, | 0x3030.. -> ASCII
local_188 = CONCAT17(c, CONCAT16(c>>1, ... CONCAT11(c>>6, c>>7) ...))
            & 0x0101010101010101 | 0x3030303030303030;
for (uVar18 = 0; uVar18 < 8; uVar18++)
    if (bits[uVar18] == '1')
        FUN_140003860(&local_1f0, uVar18);   // std::to_string -> append index
lVar4 = strtol(...);                          // the concatenated digit string
FUN_140003860(&local_1f0, lVar4 * local_1f8); // local_1f8 == position i
... append "??" ...
```

So the ciphertext token is `N_i * i`, where `N_i` is the decimal concatenation
of the indices of the set bits (digit `d` ⇒ bit position `7 - d`). Because the
packing is little-endian while the loop walks memory MSB-first, the digits come
out in reverse bit order — the off-by-one that makes a naive decode produce
`b6\x86\xe6…` instead of `FlagY{…}`.

Decryption is exact and deterministic: divide each token by its 1-based index,
then OR `1 << (7 - int(d))` for every digit `d` of the quotient.

## Steps
1. `unzip chall.zip` → `B1n.R@ans0m.exe`, `secretinfo.EX`.
2. Triage: `file` shows a native x64 PE (no .NET); `strings` reveals
   `secretinfo.EX`, `secretinfo.txt`, `invalid stoi argument` and a
   `HAHAHAHA…` decoy string — no flag in plaintext.
3. `secretinfo.EX` is ASCII: 39 decimal tokens separated by `??`, e.g.
   `156??2490??381??50268??…`.
4. Ghidra headless decompile (`analyzeHeadless … DumpDecomp.java`) →
   `FUN_140001290` is the encryptor, `FUN_140001af0` the wrapper that reads
   `secretinfo.txt` and calls it.
5. Every token is an exact multiple of its position (`156/1`, `2490/2`,
   `381/3`, …) — confirming the `× i` step.
6. Digits of the quotient are bit positions, mapped as `bit = 7 - digit`
   (the memory/iteration order flip). First token `156` → bits 6,2,1 → `0x46`
   → `F`.

## Reproduce
```bash
cd FLAG_YARD/B1n.R@ns0m
unzip -o chall.zip -d extracted/
python3 solve.py            # defaults to extracted/secretinfo.EX
```

Expected:
```
[*] tokens   : 39
[*] plaintext: FlagY{649ceac01c1beeaa36d1b6546b4e1a57}
[*] round-trip re-encrypt byte-identical: True
[+] FLAG: FlagY{649ceac01c1beeaa36d1b6546b4e1a57}
```

## Flag
`FlagY{649ceac01c1beeaa36d1b6546b4e1a57}`

Verification: re-implementing the binary's encoder and running it over the
recovered plaintext reproduces `secretinfo.EX` **byte-for-byte** (254/254
bytes), so the flag is derived exactly, not guessed from a prefix.
