---
name: ctf-crypto-attack-library
description: >
  Locates and safely adapts locally mirrored cryptographic attack
  implementations for CTF crypto challenges after their mathematical
  preconditions have been proven.
metadata:
  user-invocable: "true"
  argument-hint: "<scheme-leak-or-oracle>"
---

# Crypto Attack Library

Load `ctf-crypto` first. This library supplies tested implementation patterns;
it does not determine whether an attack applies.

## Local Sources

```text
.opencode/ctf-sources/crypto-attacks/attacks/
.opencode/ctf-sources/hacktricks/src/crypto/
.opencode/ctf-sources/dsh-ctf-mode/skills/ctf-crypto/
```

## Workflow

1. Write the scheme and leakage exactly: modulus/order, known bits, oracle
   condition, nonce behavior, encoding, and sample count.
2. Establish the attack preconditions algebraically. Examples: shared modulus,
   low exponent and enough recipients, bounded unknown bits, repeated nonce,
   smooth group order, or a valid padding distinction.
3. Locate the matching implementation without executing it blindly:

```bash
find .opencode/ctf-sources/crypto-attacks/attacks -maxdepth 2 -type d | sort
rg -n -i 'hastad|wiener|coppersmith|partial|nonce|hnp|pohlig|padding' \
  .opencode/ctf-sources/crypto-attacks/attacks
```

4. Copy only the required mathematical routine into the challenge's `solve.py`.
   Preserve source attribution in a code comment and pin the input values from
   the challenge, rather than importing a mutable checkout at runtime.
5. Add assertions: recovered factors multiply to `n`; candidate plaintext
   re-encrypts; signatures verify; every CRT residue matches; wrapper/length is
   correct. Print the flag only after those checks pass.

## Directory Hints

| Challenge evidence | Likely source directory |
|---|---|
| Factoring, small roots, partial private key, broadcast | `attacks/rsa/` |
| Biased/reused ECDSA nonce or hidden number problem | `attacks/hnp/`, `attacks/ecc/` |
| AES block/mode misuse, IV/nonce issues | `attacks/cbc/`, `ctr/`, `gcm/`, `ecb/` |
| Weak PRNG / LCG / MT | `attacks/lcg/`, `mersenne_twister/` |
| XOR/OTP reuse or stream construction | `attacks/otp/`, `rc4/` |

## Guardrails

- Run scratch code against synthetic inputs before challenge data.
- Treat Sage/Python version requirements as part of reproduction.
- Never claim a lattice attack worked because a basis was produced; verify the
  recovered secret against original public data.
- Do not send oracle probes beyond an authorized challenge service.
