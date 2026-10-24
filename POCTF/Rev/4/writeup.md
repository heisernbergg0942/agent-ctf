# An Invented Language

## Category
Reverse Engineering (POCTF 2026 — Wave 4, REV-132) — stack VM bytecode

## Summary
`vm.c` is a 56-line reference interpreter for an undocumented stack machine;
`prog.bin` is 1004 bytes of bytecode. The program **never prints anything** —
it XOR-builds a string into its 256-byte memory (`m[]`) with the repeated
pattern `push a; push b; xor; push addr; store`, then halts. The flag is
sitting in memory at halt. Recovered three independent ways (instrumented C
interpreter, Python emulator, static pattern decode), all identical.

## ISA (from vm.c)
| op | mnemonic | effect |
|---:|---|---|
| 0x01 | push imm32le | push 32-bit value |
| 0x02 | drop | pop |
| 0x03 | dup | `t = pop; push t; push t` |
| 0x04 | swap | exchange top two |
| 0x05 / 0x06 / 0x07 / 0x08 | add / sub / xor / and | binary ops |
| 0x09 | rol8 | `v = pop8 & 0xff; r = pop & 7; push rol8(v, r)` |
| 0x0A | load | `push m[pop & 0xff]` |
| 0x0B | store | `addr = pop; v = pop; m[addr] = v & 0xff` |
| 0x0C | putchar | `putchar(pop & 0xff)` |
| 0x0D | halt | stop |

Stack size 1024 (`int32_t`), memory 256 bytes (`uint8_t`).

## Steps
1. Read `vm.c` — the switch statement *is* the ISA (table above). Note the
   operand order: `store` takes the address on top, value beneath.
2. Build and run unchanged: `./ivmi prog.bin` exits 0 with **no output** — the
   README's "running it as-is may be unenlightening".
3. Disassemble the first instructions:
   ```
   01 0b000000   push 11
   01 5b000000   push 0x5b
   07            xor          -> 0x50 'P'
   01 00000000   push 0
   0b            store        -> m[0] = 'P'
   ```
   i.e. each character is `m[i] = a ^ b`, one character per 17-byte group.
4. Two recoveries:
   - **Emulate**: interpret all 296 instructions, dump `m[]` at halt.
   - **Static**: regex the bytecode for
     `01 aaaa 01 bbbb 07 01 cccc 0b` groups and emit `a^b` at `addr`.
5. Both produce the same 59-byte string.

## Reproduce
```bash
cd POCTF/Rev/4
python3 solve.py extracted/prog.bin
# or use the provided interpreter with a memory dump at halt:
gcc -O2 -o ivmi extracted/vm.c
./ivmi extracted/prog.bin            # (prints nothing)
```
Instrumented one-liner (patch halt to dump `m[]`):
```bash
python3 - <<'PY'
src=open('extracted/vm.c').read().replace('d:  free(c); return 0;',
 'd:  { int i; for (i=0;i<256;i++) if (m[i]) putchar(m[i]); putchar(10); } free(c); return 0;')
open('/tmp/vmdump.c','w').write(src)
PY
gcc -O2 -o /tmp/vmdump /tmp/vmdump.c && /tmp/vmdump extracted/prog.bin
```
Hashes: zip `55eeed5f…8bbf06`, `prog.bin 03bf9240…2881ce`,
`vm.c 1f58514b…abc934`

## Flag
`POCTF{123.1486.813864d070df1ec5.ESWMEQFST6Y2PISX25VIXHYYSR}`

## Notes
- 296 VM steps, stack empty at halt, 59 nonzero memory bytes (the flag + NUL
  padding). No `0x0C` (putchar) instruction is ever executed — the program is
  a pure memory-building exercise.
- The per-team variants differ in the XOR operand pairs (and therefore the
  flag), but the code shape is identical: 17 bytes per character, always
  `push/push/xor/push/store`.
- Same narrative thread as the other "invented machine" challenges: the
  interesting artefact is the *format*, not the runtime.
