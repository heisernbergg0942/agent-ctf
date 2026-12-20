# crema

## Category

Cryptography — AES-GCM nonce reuse / one-block GHASH forgery

## Summary

The service encrypts 16-byte slips under AES-128-GCM with a session-fixed 8-byte nonce prefix and an incrementing 32-bit receipt counter. Although receipt counters continue increasing, the effective encryption nonce repeats after **4096 slips**. Two known-plaintext receipts separated by 4096 slips therefore reuse both the CTR keystream and the GCM tag mask. Their ciphertext/tag differences recover `H^2`, where `H = AES_K(0)`, which is sufficient to forge the tag for any other one-block slip under that nonce. A second repeated pair verifies all equations before settlement. The forged `CREMA RESERVE 01` receipt was accepted in session `9c8fa074` after 4098 slips.

## Steps

1. Request `{"cmd":"help"}` and retain the connection. Each pour must carry the current command-chain nonce; subsequent pours use `next_nonce` from the previous response.
2. Pour known blocks in batches of at most 256. Keep receipts at indices `0`, `1`, `4096`, and `4097`:
   - `P0 = 00...00`
   - `P1 = 02 || 00...00`
   - `Q0 = 01 || 00...00`
   - `Q1 = 03 || 00...00`
3. For one ciphertext block `C`, no AAD, and length block `L`, GCM satisfies:

   ```text
   T = S_nonce XOR (C * H^2) XOR (L * H)
   ```

   Multiplication is in GCM's `GF(2^128)` representation. At a repeated nonce, `S_nonce` and `L*H` cancel when two tags are XORed:

   ```text
   H^2 = (T0 XOR T1) / (C0 XOR C1)
   ```

4. Confirm effective nonce reuse at distance 4096 with:

   ```text
   C_Q0 = C_P0 XOR P0 XOR Q0
   ```

   Recover `H^2` from the `(P0,Q0)` receipt pair. Independently verify the second pair:

   ```text
   C_Q1 = C_P1 XOR P1 XOR Q1
   T_Q1 = T_P1 XOR ((P1 XOR Q1) * H^2)
   ```

5. For the blocked target `M = "CREMA RESERVE 01"`, forge from the `Q1` receipt:

   ```text
   C* = C_Q1 XOR Q1 XOR M
   T* = T_Q1 XOR ((Q1 XOR M) * H^2)
   ```

   Deriving the forgery independently from the earlier `P1` receipt produces the same ciphertext and tag.
6. Submit `settle` with the latest repeated receipt nonce and the forged ciphertext/tag. The server returned:

   ```json
   {"ok":true,"settled":true,"flag":"AICA{n0nc3_r3us3_m4k3s_y0ur_0wn_t4g_6410b3706b}","slips_used":4098}
   ```

## Reproduce

From the repository root:

```bash
# Offline AES-GCM recovery/forge self-test
python3 AICACTF2026/crema/solve.py --self-test

# Live solve; uses 4098 slips and takes about five minutes at 13 slips/second
cd AICACTF2026/crema
python3 solve.py --execute
```

The successful run is recorded in `solve_run.log`, `solve_transcript.log`, and `solve_evidence.json`. The solver checks both repeated pairs and an independently derived forgery before calling `settle`.

### Failed-attempt autopsy

The first 4098-slip run cryptographically succeeded but stopped before settlement because it compared a predicted ciphertext `bytes` object directly with a receipt's hex `str`. The logged values were identical after hex decoding, and the predicted tag also matched. Root cause classification: **bad_tool_usage** (representation/type mismatch), not a wrong cryptographic hypothesis. The comparison was corrected to `predicted_s1_ct.hex()`, the captured receipts were checked offline, and a fresh remote rerun then succeeded. The failed logs are preserved as `run_typecheck_failure.log` and `transcript_typecheck_failure.log`.

## Flag

`AICA{n0nc3_r3us3_m4k3s_y0ur_0wn_t4g_6410b3706b}`
