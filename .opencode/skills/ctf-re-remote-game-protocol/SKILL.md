---
name: ctf-re-remote-game-protocol
description: Use when a remote game protocol must be reversed to win.
---
# Reverse a Remote Game Protocol to Win

Proven on: CNCC Domain (maze TUI), The Machine (VM/SPN/CA riddle).

## When
A stripped binary is a thin client for a TCP-served game/maze and the flag pops
once you win. Reversing the whole program is unnecessary — reverse only the
wire protocol / the password check.

## Domain-style maze
- `strings` leaks the full map + legend; `objdump -D -b binary` for a
  section-stripped file.
- Wire protocol is usually a tiny checksum (CRC-8) plus a stream cipher (LCG)
  over each message.
- Drive the maze with BFS from `S` to `H` sending the encoded moves; the flag
  prints at the final hub.

## The-Machine-style riddle
- At startup the binary decrypts an embedded blob holding 5 round blocks.
- Look for a 16-byte string/trailer inside the decrypted blob that is accepted
  by EVERY round (a “universal password”). You need NOT invert the VM/SPN/CA
  engines — just decrypt the blob and read the password, then send it to the
  remote service.

## Recipe
1. `strings` for progression/legend/password leaks.
2. Identify the checksum+stream formula (CRC + LCG) by replaying a captured
   request.
3. Drive playable state changes with BFS / brute the universal input.

## Pitfall
- The local flag env or a local password is NOT the CTF flag; send the winning
  input to the REMOTE service to read its env/flag.
