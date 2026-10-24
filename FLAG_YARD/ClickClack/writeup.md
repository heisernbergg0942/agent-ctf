# ClickClack

## Category
Crypto

## Summary
A singular elliptic curve ECDH challenge. The curve `y² = x³ + ax + b` has discriminant zero (nodal cubic), so the DLP is trivially solvable by mapping points to `F_p*` via the standard parametrization. The server's private key `s` is recovered from `P = s·G` using Pohlig-Hellman in `F_p*`, then the shared secret `s·Q` is computed and the AES-CBC ciphertext is decrypted.

## Steps
1. **Identify the weak curve**: `4a³ + 27b² ≡ 0 (mod p)` → the curve is singular (nodal cubic). Factor `x³ + ax + b = (x−s)(x−r)²` to find the node `(r, 0)` and the single root `s`.
2. **Map to multiplicative group**: For a nodal cubic with split node (the tangent slopes are in F_p since `r−s` is a quadratic residue), the non-singular points form a group isomorphic to F_p* via  
   `φ(x, y) = (y + √(r−s)(x−r)) / (y − √(r−s)(x−r))`.
3. **Solve DLP in F_p***: `p−1` factors into eight ~8-bit primes → Pohlig-Hellman is instant. Recover `s = 24463082242328042600680328545930156477892769117871296019487801984291293436706`.
4. **Compute shared secret**: `S = s·Q` using the challenge's `double_and_add` on the singular curve.
5. **Derive key and decrypt**: `key = SHA256(str(S.x))[:16]`, decrypt AES-CBC ciphertext with PKCS#7 padding.

## Reproduce
```bash
cd /home/kali/Documents/CTF-SanBox/FLAG_YARD/ClickClack
sage solve.sage   # DLP step (optional, s is hardcoded in solve.py)
python3 solve.py
```

## Flag
FlagY{best_vuln_P3rf3ct_f0rw@rd_S3cr3cy_1mpl3m3nt3d}
