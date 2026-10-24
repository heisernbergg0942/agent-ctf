# Hasher

## Category
Reverse Engineering

## Summary
A Windows x64 PE that validates a 39-character flag character-by-character using a custom bit-mixing hash function. Each character is hashed independently and compared against 39 hardcoded 32-bit values. Since the hash operates on a single byte, each position can be brute-forced independently (256 attempts per character).

## Steps
1. **Run the binary** to confirm it reads input and validates length (39 chars).
2. **Disassemble** with radare2 — the `main` function loads 39 uint32 hash targets onto the stack.
3. **Identify the hash function**: Each input byte goes through a sequence of XOR-shift-mix operations:
   ```
   h ^= (h << 10); h += h >> 1;
   h ^= (h << 3);  h += h >> 5;
   h ^= (h << 4);  h += h >> 17;
   h ^= (h << 25); h += h >> 6;
   ```
4. **Brute-force each position**: Build a lookup table mapping each of 256 possible byte values to its hash, then match against the 39 hardcoded targets.
5. **Verify**: Run the recovered flag through the binary — `Correct flag!`.

## Reproduce
```bash
cd /home/kali/Documents/CTF-SanBox/FLAG_YARD/Hasher
python3 solve.py
echo 'FlagY{8a5f4a15f97242c3b8d8a5fa45798aab}' | wine extracted/Hasher.exe
```

## Flag
FlagY{8a5f4a15f97242c3b8d8a5fa45798aab}
