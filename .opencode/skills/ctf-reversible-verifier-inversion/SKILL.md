---
name: ctf-reversible-verifier-inversion
description: Use when a binary verifier runs reversible byte transforms.
---
# Reversible Verifier Inversion

Proven on: CNCC Deathnote, Stonks, SenpaiNoticeMe, ZaWarudo, NerverGonna.

## Pattern
Stripped/static binaries verify a flag-typed input via a chain of **byte-wise
reversible** transforms compared to an embedded target:
- 256-byte S-box substitution
- forward AND backward prefix sums mod 256
- rotate-left by round rotation
- XOR with a round key
- optional Feistel structure: split halves, F(R,K) = sbox+sum+xor, N rounds

## Attack
Extract embedded tables/round keys (Ghidra for table pointers, strings for
blobs), then invert the chain BACKWARD. Un-XOR is `^ key`; forward prefix sum
inverts right-to-left; backward prefix sum inverts left-to-right; Feistel
reverses by applying the same F in reverse.

## Pitfalls
- The success block may print a DECOY flag (e.g. `wrong_p4g3`) — the real flag
  is whatever the verifier actually accepts. Prove by running the solver and
  requiring binary verification.
- Fixed input length (e.g. 30/39 bytes) and a flag wrapper confirm the pattern.
