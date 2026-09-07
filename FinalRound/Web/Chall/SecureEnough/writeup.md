# Secure Enough

## Category
Web

## Summary
The portal exposed its `.git` directory. Reconstructing the repository leaked the Go source and SQLite database, including username `danikeo` with a weak CRC32 password hash. Any CRC32 preimage logs in, and the authenticated `/run` route executes arbitrary bash. The container also had SUID `/usr/bin/tee`, which allowed appending a UID 0 user to `/etc/passwd` and reading `/root/flag.txt`.

## Steps
1. Fetch `/.git/HEAD`, `/.git/index`, the commit object, trees, and blobs to reconstruct the source.
2. Read `data/app.db`: `danikeo|7c5e6ea3`.
3. Generate a 14-byte password whose CRC32 is `7c5e6ea3`.
4. Log in with `Accept: application/json` to receive a bearer token.
5. Use `/run` for command execution and identify SUID `/usr/bin/tee`.
6. Append a temporary UID 0 account to `/etc/passwd`, `su` to it, and read `/root/flag.txt`.

## Reproduce
```bash
python3 FinalRound/Web/Chall/SecureEnough/solve.py --target http://54.151.159.120:8880
```

## Flag
MPTC{h3_d0esnt_kn0w_1t_y3t_that_i_left_a_backd00r}
