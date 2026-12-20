# Covert Pixel Dispatcher

## Category
Steganography — PRNG-permuted, dynamic-channel PNG LSB

## Summary
The avatar stores a compressed C2 JSON payload in pixel least-significant bits. Coordinates are shuffled with Python's Mersenne Twister seeded by the CRC32 of the PNG IHDR data, while the channel for each pixel is selected as `(x + y) % 3`. The incident report describes the exact extraction routine.

## Steps
1. Read the 13-byte IHDR data at PNG offsets 16–28 and calculate its CRC32. The result is `0xd7fb37af`.
2. Create all 300×300 `(x, y)` coordinates in row-major order and shuffle them with `random.Random(seed)`.
3. For every shuffled coordinate, append the LSB of RGB channel `(x+y)%3`.
4. Decode the first 32 bits as a big-endian length, decode that many payload bytes, zlib-decompress them, and parse the resulting JSON.
5. Read `operator_flag` from the C2 JSON.

## Reproduce
```bash
cd Armstrongctf/Steganography/2
python3 solve.py
```

## Flag
AJCCBC{prng_p1x3l_m4tr1x-aa502a8afd103b526bf8d3f8a8a8f663}
