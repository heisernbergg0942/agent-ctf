# Forged Alliance

## Category
Crypto

## Summary
The desk used NIST P-256 ECDSA and required a quorum of two signers. Two gate implementations reused an unknown but fixed high nonce prefix, leaving only a bounded low portion per signature. Differencing ECDSA equations from the same gate removes that prefix; an HNP lattice then recovers each private key. Fresh signatures on the prohibited ratification memo satisfy the quorum.

## Steps
1. Read the council JSON and collect the published budget of 80 routine signatures from each of the seven gate IDs.
2. For each signature, compute `t = r/s` and `a = H(message)/s` modulo the P-256 order, so `k = a + t*d`.
3. Difference every equation against the first signature from its gate. This cancels the shared nonce prefix and leaves bounded errors `u_i-u_0`.
4. Reduce the resulting HNP lattice for each public key and validate candidate scalars by checking `d*G == Q`.
5. Sign the exact `target_hex` bytes with two recovered private keys and submit both `(id, r, s)` triples at counter 3.

## Reproduce
```bash
# fpylll makes the 80-signature lattice reduction fast enough for the live idle timeout.
PYTHONPATH=/tmp/opencode/fpy/usr/lib/python3/dist-packages \
LD_LIBRARY_PATH=/tmp/opencode/fpy/usr/lib/x86_64-linux-gnu \
python3 FinalRound/Crypto/ForgedAlliance/solve.py \
  --host 47.131.225.172 --port 14602 --per-signer 80 --biases 20 --bkz 20
```

Fresh verified response:
```text
[accepted] six-gates quorum forged
[flag] LMC{take_a_number_it_will_not_help}
```

## Flag
LMC{take_a_number_it_will_not_help}
