# NiocesUpate — Shift Register Audit Key Recovery

## Category
Crypto (ECDSA Biased Nonce Lattice Attack)

## Summary
An incident response scenario where an ECDSA signing service on **secp256k1** used a "quantized counter" as its nonce source: `k = (counter // quantum) * quantum`. This makes every nonce a multiple of `quantum = 2^18`, zeroing out the low 18 bits — a severe nonce bias. With 16 signed audit records and the public key, a lattice reduction (LLL) attack on the Hidden Number Problem (HNP) recovers the private scalar, which is then used to decrypt an AES-256-GCM sealed flag.

## Steps

1. **Verify signatures** — All 16 hashes match SHA-256 of the message strings. All `r` values are unique (no trivial nonce reuse).

2. **Determine the quantum** — The calibration note says the quantum is a power of two with exponent in [18, 31]. The `LEGACY_QUANTUM = 0x01000000 = 2^24` in `sign_service.py` is explicitly marked as a stale branch value. The correct exponent is discovered by trying each and verifying all 16 signatures.

3. **ECDSA HNP lattice construction** — For each signature: `s_i * k_i ≡ h_i + r_i * d (mod n)`. Since `k_i = Q * t_i` where `t_i < n/Q ≈ 2^238`, we eliminate `d` between pairs and build a lattice where the short vector reveals `t_0`. The lattice is (m+1) × (m+1) with the curve order `n` on the diagonal and the HNP coefficients `A_i = u_i * u_0^{-1} mod n` in the last two rows.

4. **LLL reduction** — SageMath's LLL finds the short vector at **exponent 18**, yielding `t_0` from which `k_0 = Q * t_0` is computed, and `d = r_0^{-1} * (s_0 * k_0 - h_0) mod n`.

5. **Verification** — The recovered `d` satisfies `d * G == Q` (pubkey match) AND all 16 nonces `k_i` are exact multiples of `2^18`.

6. **Decryption** — `AES_key = SHA256(d.to_bytes(32, 'big'))`. Parse `sealed_flag.bin`: 5-byte magic `WBSG1`, 12-byte GCM nonce, ciphertext || 16-byte tag. AAD = `CRY-03`.

## Reproduce
```bash
cd CTF7/NiocesUpate
sage solve.sage              # LLL to recover d
python3 verify_and_decrypt.py # Verify + decrypt
```

## Key Values
```
Private scalar d = 0xf757acbadcb14f5fcf9ce5d80b54a633888ad75735dc594444517769e630d6a0
Quantum        = 2^18 = 0x40000
AES-256-GCM key = d28fd4cbf28541036d9651c13cc9b35dfd85dd5abbc801147d237f481aaffd98
```

## Flag
```
CREST{FORENSIC_NONCE_ALIGNMENT_V3}
```
