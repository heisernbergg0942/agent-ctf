# leakycrt

## Category
Crypto

## Summary
`setup.py` signs a known message with a **half-finished RSA-CRT signature** and publishes both
halves:

```python
s1 = pow(h, dp, p)      # dp = d mod (p-1),  h = sha256(b'an arbitrary message')
s2 = pow(h, dq, q)
```

Each half is congruent to `h^d` modulo *its own prime only*. By Fermat, `s1 ≡ h^d (mod p)`, so

```
s1^e ≡ h^(dp·e) ≡ h (mod p)          while s1^e is NOT ≡ h (mod q)
```

so `p` divides `s1^e − h` and **`p = gcd(pow(s1, e, n) − h, n)`**. Symmetrically
`q = gcd(pow(s2, e, n) − h, n)`. Each half leaks its own prime independently — two separate
recoveries that must be complementary, which is a free verification. Then the usual RSA decryption.

## Steps
1. Take `h = int.from_bytes(sha256(b'an arbitrary message').digest(), 'big')`.
2. `p = gcd(pow(s1, e, n) − h, n)`; `q = gcd(pow(s2, e, n) − h, n)`.
3. Assert `p·q == n` (the two halves must give the two complementary primes) and `p != q`.
4. `d = inverse(e, (p−1)(q−1))`, `m = pow(c, d, n)`, `long_to_bytes(m)`.

## Reproduce
```bash
cd "FLAG_YARD/leakycrt"
python3 solve.py out.txt
```

## Verification
```
[*] n = 2048 bits, e = 65537, msg = b'an arbitrary message'
[*] gcd(s1^e - h, n) = 1362912754899281000763547366159586568921121716536334259302937336791921...981169
[*] gcd(s2^e - h, n) = 1479576306133803096508698091325688478663643043771656785008091276033873...453037
[+] n factored: both halves agree, p*q == n  (independent recoveries)
[+] verified s1^e == h (mod p) and s2^e == h (mod q)
[*] decrypted: b'FlagY{f6fdd9f8ac38f5397731a3be3856c904}'
```
* The two halves each produce a factor *independently* and they multiply to `n` — a coincidence can
  be ruled out, since a wrong `p` would not pair with `q` from the other equation.
* The Fermat relations were re-checked explicitly (`pow(s1, e, p) == h % p`, `pow(s2, e, q) == h % q`).
* The decryption round-trips: `pow(m, e, n) == c`.

The generalisable point: **any value that equals `h^d` modulo one prime but not the other leaks that
prime via `gcd(value^e − h, n)`** — it does not have to be a full signature. A half-finished CRT
signature (or a signature computed with only one of `dp`/`dq`) is exactly that.

## Flag
FlagY{f6fdd9f8ac38f5397731a3be3856c904}
