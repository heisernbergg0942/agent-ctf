# Echo KEM

## Category
Cryptography — biased LWE / lattice CVP

## Summary
The private key is not an unbiased LWE secret: every coefficient is `40 + x_i`, where `x_i` is ternary. Removing the public bias transforms the public key into a low-noise, 32-dimensional bounded-LWE instance. LLL reduction and Babai nearest-plane recover the ternary offset, allowing normal decapsulation and AES-CTR decryption.

## Steps
1. Use the public `A`, `b`, modulus `q`, and bias `40` to calculate `b' = b - 40*A*1 (mod q)`.
2. Model `b' = A*x + e (mod q)`, with `x_i` in `{-1,0,1}` and `e_i` in `[-2,2]`.
3. LLL-reduce the row lattice `[I | A^T; 0 | qI]`, then apply Babai nearest-plane to `(0^32 | b')`.
4. Verify the recovered vector is ternary and all public-key residuals are bounded by two, restore the private key as `40+x`, and decapsulate the ciphertext.
5. Hash the recovered 16-byte shared secret to derive the AES-256 key and decrypt the AES-CTR flag payload using the supplied implementation.

## Reproduce
```bash
cd Armstrongctf/crypto/3
python3 solve.py
```

## Flag
AJCCBC{lll_sh0rt_v3ct0r_lwe_brk-5a5c640312c6ee24db460c9dab89f99a}
