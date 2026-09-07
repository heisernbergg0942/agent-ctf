# The Machine

## Category
Reverse Engineering

## Summary
`the-machine` is a stripped, PIE ELF ("COFFEE MACHINE") that at startup
decrypts an embedded 0xed4-byte blob and then plays 5 rounds. Each round asks
for a 16-byte (32-hex-char) input and validates it through **three engines** —
a register VM ("Cog"), a 64-round SPN ("Weave"), and a 64-round elementary
cellular automaton ("Pulse"). Only when all 5 rounds pass does the binary print
its `FLAG` environment variable.

The decrypted blob holds 5 self-contained round blocks (`0x2f4` bytes each:
opcode map, VM bytecode, SPN key/S-box/round constants, CA rule/rotation tables,
and two target values) followed by a 16-byte trailer:

```
Th3_M4ch1n3_2026
```

That string, hex-encoded (`5468335f4d346368316e335f32303236`), is the
**universal password** — it is accepted by every round ("three engines … all
order the same drink"). This is the "low hanging fruit": you don't have to
invert the engines at all, just decrypt the blob and read the password.

Sending that password to the remote `nc` service passes all 5 rounds and makes
it print its `FLAG` env var — the real flag (`Th3_M4ch1n3_2026` is only the
password, not the flag).

## Steps

1. **Static triage** — `file` shows a stripped 64-bit PIE; `strings` reveals
   `ROUND %d`, `INPUT> `, `FLAG`, `OK_NO_FLAG`, `LD_PRELOAD=`, and the coffee
   ASCII art. `objdump` shows `main` (0x10c0) plus three engine routines
   (0x1470, 0x15d2, 0x1723) and a validator (0x1895).

2. **Find the decryptor** — `init` (0x13c0) builds a 16-byte XOR key from the
   13-DWORD table at `.rodata` offset `0x4fc0` (`key[i] = (u32(0x4fc0 + 4*(i%13)) >> ((i*7)&31)) & 0xff`)
   and XORs `0xed4` bytes of ciphertext at `0x40e0` into the BSS at `0x70a0`.

3. **Decrypt and dump** — running that decryption in Python reveals 5 blocks of
   `0x2f4` bytes and the trailer `Th3_M4ch1n3_2026` at offset `0xec4`.

4. **Understand the three engines** (for completeness / verification):
   - *Cog* (VM): 100 16-bit instructions; `opcode = insn>>12` indexes
     `block[0:16]` which selects one of 12 ops (MUL/XOR/ADD const, ROL, ROR,
     NOT, NEG, SWAP, MOV, XOR/ADD/SUB reg). Result = XOR of the 4 registers.
   - *Weave* (SPN): 64 rounds of keyed shift-right (`x>>1 ^ key[i]` when LSB
     set), sequential diffusion (`w[i] ^= rol(w[i+1], rot)`), and an S-box
     (`w[i] = rol(sbox[rc^w[i]] ^ w[i], sbox[(rc^w[i])+1])`). Result = XOR of
     the 4 words.
   - *Pulse* (CA): 64 rounds of Wolfram elementary cellular automaton — each
     bit's next state is `rule[(bit_left<<2)|(bit<<1)|bit_right]`, then the
     output words are XORed with rotated golden-ratio multiples and rotated.
     Result = the first word.

   The validator (0x1895) requires `f1 == f2 ^ t1` and `f3 ^ t2 == f2 ^ t1`,
   where `t1 = block[0x2ec]`, `t2 = block[0x2f0]`.

5. **Solve** — feed `5468335f4d346368316e335f32303236` for all 5 rounds. The
   binary replies `OK` five times and prints the flag. Reimplementing all three
   engines confirms the trailer satisfies both constraints on every round.

6. **Fetch the real flag** — resolve the live target and send the password:

   ```bash
   curl -s https://challenges.cncc-2026.xyz/23 -H "Authorization: <ctfd token>"
   # => 54.179.146.251 31429
   printf '5468335f4d346368316e335f32303236\n%.0s' {1..5} | nc 54.179.146.251 31429
   # => MPTC{p05t_x0r_p34c3_tr34ty_s1gn3d}
   ```

## Reproduce

```bash
python3 "FinalRound/ReverseEnginner/The Machine/solve.py" \
  "FinalRound/ReverseEnginner/The Machine/the-machine"

# or, to also fetch the real flag from the live service:
python3 "FinalRound/ReverseEnginner/The Machine/solve.py" \
  "FinalRound/ReverseEnginner/The Machine/the-machine" \
  --host 54.179.146.251 --port 31429
```

Or interact directly:

```bash
printf '5468335f4d346368316e335f32303236\n%.0s' {1..5} | \
  FLAG='MPTC{...}' ./the-machine
```

For the remote: `nc HOST PORT`, send the same 32-hex line five times, and the
service prints the flag.

## Flag
MPTC{p05t_x0r_p34c3_tr34ty_s1gn3d}
