# Click-Clack

## Category
Crypto

## Summary
The TLS-like handshake uses ECDH on a singular elliptic curve. Its discriminant
is zero, so the curve group can be mapped to the multiplicative group of the
finite field. The order of that group, `p - 1`, is smooth, making the server's
ECDH secret recoverable with Pohlig-Hellman. That secret reproduces the shared
AES key and decrypts the captured CBC ciphertext.

## Steps
1. Read `clickclack.py` and extract the curve, public points, IV, and ciphertext
   from `output.txt`.
2. Check the curve discriminant:
   `4*a^3 + 27*b^2 = 0 (mod p)`. This proves that the curve is singular.
3. Find its repeated root with `r = -3*b/(2*a) mod p`. The curve equation then
   factors as `y^2 = (x-r)^2(x+2r)`.
4. Let `s = sqrt(3*r)` and `t = y/(x-r)`. Map each nonsingular point to
   `u = (t+s)/(t-s)` in `F_p^*`. Elliptic-curve addition becomes
   multiplication under this map.
5. Solve `u(server_public) = u(G)^server_secret mod p`. Here `p-1` factors into
   small approximately 32-bit primes, so Pohlig-Hellman solves the discrete log
   efficiently. The recovered server scalar is:

   ```text
   24463082242328042600680328545930156477892769117871296019487801984291293436706
   ```

6. Compute `shared = server_secret * client_public`, derive
   `SHA256(str(shared.x))[:16]`, and decrypt the captured data as AES-CBC using
   its first 16 bytes as the IV.

## Reproduce
```bash
python3 BlackHATCTF/Crypto/Clickclack.zip/solve.py
```

Expected output:
```text
[+] FLAG: FlagY{best_vuln_P3rf3ct_f0rw@rd_S3cr3cy_1mpl3m3nt3d}
```

## Flag
`FlagY{best_vuln_P3rf3ct_f0rw@rd_S3cr3cy_1mpl3m3nt3d}`
