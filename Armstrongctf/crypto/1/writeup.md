# SCADA Pulse

## Category
OT / ICS Forensics and Cryptography

## Summary
HydraPulse encrypts each telemetry payload with consecutive little-endian outputs of a 64-bit LCG. The five routine packets reveal five known plaintext/ciphertext pairs, hence five consecutive LCG states. Recovering the multiplier and increment decrypts the emergency transmission, which shows that `PUMP_STATION_07` received an emergency-shutdown command.

## Steps
1. XOR each eight-byte routine ciphertext with its known JSON plaintext and interpret the result as a little-endian 64-bit integer. This yields consecutive LCG states.
2. For consecutive states `x0`, `x1`, and `x2`, calculate `a = (x2-x1) * (x1-x0)^-1 mod 2^64`; the observed first difference is odd and therefore invertible.
3. Calculate `c = x1 - a*x0 mod 2^64` and verify the recurrence against all five recovered states.
4. Continue the LCG from the fifth routine state, serialize each output little-endian, XOR that keystream with the emergency ciphertext, and extract the token.

## Reproduce
```bash
cd Armstrongctf/crypto/1
python3 solve.py
```

## Flag
AJCCBC{lc_prng_st4t3_r3c0v3ry-7d006fe85184fdb00350647e604acd3a}
