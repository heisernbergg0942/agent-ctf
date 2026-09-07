# Domain Expansion

## Category
Reverse Engineering

## Summary
`domain` is a 104 MB, section-stripped PIE ELF — the **thin client** for a
TCP-served maze/roguelike ("COFFEE MACHINE"-style TUI). The giant payload is
anti-tamper "domain material": a `H1DXROM` header plus ~100 MiB of PRNG filler.
Reversing the small `.text` shows the whole wire protocol is a CRC-8 checksum
plus a classic LCG stream cipher, and the game is a multi-layer grid maze
(walls `#`, paths `.`, start `S`, stairs `>`, player `@`, final hub `H`, keys
`K`, items `I`). The flag is printed once the player reaches the final hub, so
the solve is: reverse the protocol and drive the maze with BFS.

## Steps

1. **Triage** — `file` shows a stripped, PIE ELF with **no section headers**
   (`objdump` needs `-D -b binary`). `strings` leaks the full TUI: maze map,
   legend (`# Wall . Path S Start > Stairs @ Player H Final hub K Key I Item`),
   status panel (layer/health/keys/used/score/time), and "domain material
   rejected" / "protocol handshake failed".

2. **Locate the "domain material"** — program header shows a ~100 MiB LOAD
   segment. The startup check (`0x2080`) verifies a `H1DXROM\0BARRIER\0` magic
   at `0x3b20`, a few magic bytes (`0x4a27==2`, `0x4a71==0x1e`, `0x4af8==0x1f`),
   and derives the protocol keys by XORing fixed constants over bytes at
   `0x3b60` / `0x3ba0`:

   | addr | derivation | value | meaning |
   |---|---|---|---|
   | `0x640515c` | `blob[0x3b60]^0x6d` | `0x44` | packet magic `'D'` |
   | `0x640515d` | `blob[0x3b61]^0x31` | `0x58` | packet magic `'X'` |
   | `0x640515e` | `blob[0x3b62]^0x5c` | `0xa7` | CRC-8 init |
   | `0x640515f` | `blob[0x3b63]^0x9d` | `0x31` | CRC-8 poly |
   | `0x6405160` | `u32(0x3ba0)^0x93c467e1` | `0xd06a1a5e` | keystream XOR |
   | `0x6405164` | `u32(0x3ba4)^0x1b56c4e9` | `0x045d9f3b` | seed mul |
   | `0x6405168` | `u32(0x3ba8)^0xd3a2646c` | `0x41c64e6d` | LCG mul |
   | `0x640516c` | `u32(0x3bac)^0x49ba8341` | `0x3039` | LCG add |
   | `0x6405170` | `blob[0x3bb0]^0x7b` | `0x18` | seed shift (24) |

3. **Reverse the protocol** (functions `0x16c0` send / `0x1d00` recv, helpers
   `0x21a9` CRC-8 and `0x21db` keystream):

   * Every packet is `'D' 'X' <sid> <type> <len_lo> <len_hi> <crc8> [payload]`.
   * `crc8 = crc8({sid, type, len_lo, len_hi} + plaintext)`, init `0xa7`, poly `0x31`
     (MSB-first, `if bit: x = (x<<1)^0x31 else x<<1`).
   * payload is XORed with an LCG keystream seeded from `(sid, type)`:
     `seed = (sid*0x045d9f3b) ^ 0xd06a1a5e ^ (type<<24)`, then per byte
     `seed = seed*0x41c64e6d + 0x3039`, `key = (seed>>16)&0xff`.
   * **Client** packets use `type` 1–5 (`1` handshake, `2` redraw, `3` move with
     1-byte direction `0=up 1=down 2=left 3=right`, `4` use altar, `5` quit) and a
     per-connection **sequence number** `sid` that starts at 0 and increments
     after every send. **Server** replies use `type == 0x80` (the client rejects
     anything else) and a payload of ≥ `0x54c` bytes.

4. **Verify against the real binary** — a local mock server captured the client's
   exact handshake `44580001000055` and a move `4458010301004a65`, confirming
   `crc8({0,1,0,0})=0x55`, `crc8({1,3,1,0,3})=0x4a`, and `keystream(1,3)[0]=0x66`
   (so encrypted direction `3^0x66=0x65`). The reimplemented client reproduces
   these byte-for-byte.

5. **Game state layout** (server payload, ≥1356 bytes):
   `[0]=layer, [3]=health, [4]=keys, [5]=total_keys, [6]=used, [8]=score(word),
   [0xa]=time(word), [0xd..]=message`, then the **24×52 maze grid** starting at
   offset `108` (row-major).

6. **Bot** — `solve.py` reimplements the protocol and drives the game: parse the
   grid, locate `@`, BFS to the nearest goal (`H` → `>` → `K` → `I`), then send
   one move at a time, scanning every response for `MPTC{…}`.

## Reproduce

```bash
# resolve the live instance (returns HOST PORT)
curl -s https://challenges.cncc-2026.xyz/21 -H "Authorization: <ctfd token>"

# then run the bot
python3 "FinalRound/ReverseEnginner/Domain/solve.py" HOST PORT
```

## Status / Flag

The protocol and bot are fully verified (byte-for-byte against the shipped
client via a local mock server). However, the **live instance is currently
down** — `13.212.186.238:31361` (and the client itself) return
`ECONNREFUSED`, while the sibling challenge on `54.179.146.251` stays up.
The flag is served only by the game on reaching the final hub, so it cannot be
captured until the instance is restarted.

## Flag
`MPTC{…}` — pending live instance (server down: connection refused)
