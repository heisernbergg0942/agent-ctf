# Seal Box

## Category
Crypto — Advanced+

## Summary
The box uses RSA signatures with CRT and refuses to sign the target docket.
Its field-technician self-test disables verify-before-release while the supply
is marginal, so it occasionally returns a signature with one correct CRT half
and one faulty half. A single faulty signature factors the public modulus via
the Bellcore RSA-CRT fault attack. Reconstructing the private exponent then
allows an offline signature over the blocklisted docket's published digest.

## Steps
1. `MAN 3` documents the 128-byte signing block as
   `00 01 FF...FF 00 SHA256(text)` with 93 `FF` bytes.
2. `MAN 4`, `MAN 6`, and the technician-only `MAN 7` reveal that maintenance
   `SELFTEST` signs under marginal supply and releases output without checking
   it. The blocklist still applies, so use an innocent text such as `probe`.
3. Repeat `SELFTEST probe`. Correct signatures satisfy `s^e = m (mod N)` and
   give `gcd(s^e-m, N) = N`. For a faulty CRT signature, one congruence remains
   correct and the other does not, so `gcd(s^e-m, N)` is one 512-bit prime.
4. Compute the other prime as `q = N/p`, then
   `d = e^-1 mod ((p-1)(q-1))`.
5. `DOCKET` publishes the target SHA-256 digest. Assemble its documented
   signing block, calculate `seal = block^d mod N`, and verify the result
   offline with the public exponent.
6. Submit that forged signature with `PRESENT`. The equipment accepts docket
   `4471-C` and releases the holding.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Crypto/SealBox/solve.py \
  ec2-35-91-184-244.us-west-2.compute.amazonaws.com 1987
```

The fault is intermittent; the solver retries up to 128 times by default.

## Flag
`flag{s34l_b0x_pr0_61a7993e9e}`
