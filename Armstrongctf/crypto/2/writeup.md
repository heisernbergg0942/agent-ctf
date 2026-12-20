# Ticket Sentinel

## Category
Cryptography — AES-GCM nonce reuse / GHASH forgery

## Summary
Both intercepted tickets use the same GCM nonce. Their known plaintexts expose the reused CTR keystream, while the equal-length ciphertext/tag pairs yield a polynomial relation in the GHASH key `H`. Recovering `H` and the shared GCM tag mask makes it possible to generate the committed ticket for the master credential export command.

## Steps
1. XOR ticket 1's known plaintext and ciphertext to recover its CTR keystream, then use its first 64 bytes to encrypt the target command.
2. Build the equal-length GHASH relation `ΔT = ΔC0·H^6 + ... + ΔC4·H^2` over GF(2^128). The length block cancels because both captured ciphertexts are 65 bytes.
3. Compute `gcd(f(X), X^(2^128)-X)` to isolate the GF(2^128) root and recover `H = 5599a99531b8bc5a00d2fdfe9bdb523c`.
4. Derive the reused tag mask with `E_K(J0) = T1 XOR GHASH_H(C1)`, compute the target tag, verify `SHA256(ciphertext || tag)` against the service commitment, and submit the pair locally.

## Reproduce
```bash
cd Armstrongctf/crypto/2
python3 solve.py
```

## Flag
AJCCBC{gcm_f0rb1dd3n_gh4sh_k3y-c0df528bedafd8af5cb5a6e7cb78231b}
