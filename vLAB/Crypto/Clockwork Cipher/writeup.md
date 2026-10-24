# Clockwork Cipher

## Category
Crypto

## Summary
Flask banking app (`http://localhost:8000`, reached via SSH tunnel `-L 8000`) exposing four
independent crypto weaknesses. Each yields one fragment of the passphrase that `POST /flag`
requires; concatenating the four fragments gives `cl0ckw0rk_t1m3d_0ut`, which the app exchanges
for the flag.

## Steps
1. **Padding oracle** — the decrypt endpoint distinguishes padding errors from other failures,
   giving a classic CBC padding oracle (confirmed by reading the app source over SSH).
   Fragment: `cl0ck`.
2. **HMAC timing side channel** — tag comparison is non-constant-time (~5 ms per matching byte),
   so the tag is recovered byte-by-byte. Fragment: `w0rk_t`.
3. **Stream cipher key reuse** — the stream layer XORs a repeating 4-byte key (`0bf428e5`),
   recovered from a known plaintext/ciphertext pair. Fragment: `1m3d_`.
4. **RSA shared prime** — two moduli share a factor, so `p = gcd(n1, n2)` splits both and the
   message decrypts directly. Fragment: `0ut`.
5. Concatenate the fragments and `POST /flag`.

## Reproduce
```bash
python3 vLAB/Crypto/Clockwork Cipher/solve.py
```

## Flag
vLAB{cl0ckw0rk_t1m3d_0ut}
