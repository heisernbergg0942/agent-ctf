---
name: ctf-web-git-recovery-weak-hash
description: Use when a site leaks a .git dir or a weak password hash.
---
# Recover Exposed .git + Weak Password Hash Login + SUID Privesc

Proven on: CNCC SecureEnough.

## Rebuild the repo from /.git
Fetch `/.git/HEAD` -> branch, `/.git/index`, commit/tree/blob objects and
reassemble: `git-dumper` or manual. Reconstruct the source, then grab the SQLite
DB (`*.db`) for the credential: `danikeo|7c5e6ea3` (a CRC32 password hash, not
bcrypt/sha).

## Login with any CRC32 preimage
```python
import zlib, random
for pw in gen():                        # 14-byte printable string
    if zlib.crc32(pw.encode()) & 0xFFFFFFFF == 0x7c5e6ea3:
        break
# login with Accept: application/json to get a bearer token
```
Any printable preimage passes, not just the original.

## Post-auth RCE
- An authenticated `/run` (or similar) endpoint executes arbitrary bash.
- Container privesc: find SUID tools. `tee` (SUID) lets you append a UID-0 row:
  `echo 'own::0:0:root:/root:/bin/bash' | tee -a /etc/passwd`, then `su own`
  (no password required) and read `/root/flag.txt`.

## When to suspect
- `/.git` responds; a numeric-hash password field (CRC32/32-bit) in the DB.
- A “run command” admin endpoint after auth.

## Pitfall
- CRC32 is order/case-insensitive enough that many preimages exist; generate
  until your `Accept`-negotiated login returns the bearer token.
