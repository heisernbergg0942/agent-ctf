---
name: ctf-pwn-rop-orw-chain
description: Use when PWN has seccomp or no shell; build an ORW chain.
---
# ROP open/read/write flag.txt (ORW)

Proven on: CNCC NEw "The Great Pivot", The Matrix (VM), Mra (AArch64 syscall).

## When
Seccomp (or a missing execve gadget) means no shell — read the flag with an
ORW syscall chain: `open('flag.txt',0)` -> `read(fd,buf,0x100)` ->
`write(1,buf,0x100)`.

## Per-arch
- x86-64 libc: leak libc (e.g. `puts(puts@got)`), then use `syscall; ret` or
  libc `open/read/write` gadgets.
- AArch64: syscall ROP popping `x0,x1,x2,x8` then `svc #0` (`x8` = syscall number).

## Stack pivot
If the overflow is tiny / only controls saved RIP: stage a large ROP into a
writable global (`.bss`) first (attacker-chosen length), then pivot with
`pop rsp; ret` to a controlled qword in a command buffer (`cmd\x00` + bytes).

## Gotchas
- Remote process may have fds 0-5 open -> `open()` returns fd 6; read that fd,
  not a hardcoded 3.
- If the flag file is XOR-scrambled at rest, add the transform after read.
- Full RELRO + PIE is fine for ORW once you leak PIE and libc.

## Sequence
leak -> stage in .bss -> pivot -> leak libc -> fopen/read/write ROP -> cat.
