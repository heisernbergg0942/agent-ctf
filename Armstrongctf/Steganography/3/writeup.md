# Silent Resonance

## Category
Steganography / Ultrasonic binary FSK

## Summary
The sensor log identifies a narrow-band anomaly between 2.000 and 24.080 seconds. The 48 kHz mono audio carries a 20 ms-per-symbol binary FSK transmission: 19 kHz represents zero and 20 kHz represents one. Demodulating the 1,104 bits produces an `aa55`-framed payload containing the verification token.

## Steps
1. Use the sensor timing to isolate 2.000–24.080 seconds of the 48 kHz PCM signal.
2. Split the interval into 20 ms (960-sample) symbols.
3. Correlate every symbol with 19 kHz and 20 kHz reference tones; choose the stronger carrier as bit zero or one, respectively.
4. Assemble bits MSB first into bytes. The resulting frame begins `aa55 0086`, where `0x0086` specifies the 134-byte payload length.
5. Search the decoded payload for the containment token.

## Reproduce
```bash
cd Armstrongctf/Steganography/3
python3 solve.py
```

## Flag
AJCCBC{ultr4s0n1c_c0v3rt_str34m-7b946b9a3e02bc26d15e3d8e51b28257}
