# Nonce Leakage

## Category
Crypto (secp256k1 ECDSA partial nonce leakage)

## Summary
Each signature leaks the upper 248 bits of its nonce, leaving only eight unknown low bits. Writing `k_i = (leak_i << 8) | low_i`, there are just 256 possible nonces per signature. Each candidate nonce gives a private-key candidate through `d = (s_i*k_i - z_i) / r_i mod n`. Intersecting the eight 256-element candidate sets yields one private key; no lattice reduction is needed. The encrypted flag is decoded by XOR with a repeated SHA-256 digest of the raw 32-byte big-endian private scalar.

## Steps
1. Enumerate all 256 low nonce bytes for each signature and compute the corresponding private-key candidate.
2. Intersect the candidate sets across all eight signatures. The unique result is:
   `84331172793571343118467952114742513671658753086447497951200079284062563161947`.
3. Independently verify that `d*G` equals the supplied public key. For every signature, recover the matching nonce and verify its leaked upper bits, `r == x(k*G) mod n`, the ECDSA equation, and `z == SHA256(message)`.
4. Compute `SHA256(d.to_bytes(32, "big"))` and XOR its digest, repeated as necessary, with the 39-byte ciphertext. This yields a printable, correctly delimited NVR flag.

## Reproduce
From the repository root:

```bash
python3 -m py_compile FinalRound/Crypto/NonceLeakage/solve.py
python3 FinalRound/Crypto/NonceLeakage/solve.py
```

Fresh output ends with:

```text
[+] Verified d*G == Q and all 8 nonces/signatures
[+] FLAG: NVR{partial_nonce_leakage_breaks_ecdsa}
```

## Flag
`NVR{partial_nonce_leakage_breaks_ecdsa}`
