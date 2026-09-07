---
name: deepseek-ctf-crypto-prng
description: Crypto and PRNG challenges leveraging DeepSeek V4 Pro math reasoning
---

# Crypto / PRNG — DeepSeek Optimized

DeepSeek V4 Pro is strong at mathematical reasoning but weak at tool chaining.
Structure crypto challenges as **pure math problems** with minimal tool
interaction.

## Workflow

1. **Extract parameters** (one command)

   ```bash
   curl -s http://TARGET/params | python3 -m json.tool | tee ./artifacts/params.json
   ```

2. **Analyze mathematically** (DeepSeek's strength)

   Given values, answer these questions explicitly:

   - Prime `p`: is `p` small enough to factor or brute-force (`log2(p) < 40`)?
   - Modulus `n`: can it be factored (small factors, shared factors, Fermat)?
   - Public exponent `e`: is `e` small (Wiener / Coppersmith / Hastad)?
   - Sequence: is it an LCG, LFSR, Legendre symbol, or custom PRNG?
   - Is there a known-plaintext or oracle pattern (padding, timing, error)?

3. **Generate standalone Python script**

   - Pure Python + standard library when possible.
   - `sympy` is acceptable if already installed.
   - Save to `./scripts/solve.py`.
   - Do not run automatically; human reviews first.

4. **Execute and verify**

   ```bash
   python3 ./scripts/solve.py | tee ./artifacts/solve_output.txt
   ```

## Pattern: Legendre Symbol PRNG

Example structure for a One-Trick-Pony-style challenge:

```python
#!/usr/bin/env python3
from sympy import legendre_symbol
import hashlib

p = 17179869143          # Extract from challenge
target_hmac = "b2e6..."  # Extract from debug output


def generate_sequence(seed, length):
    bits = []
    for i in range(length):
        bit = 1 if legendre_symbol(seed + i, p) == 1 else 0
        bits.append(bit)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            if i + j < len(bits):
                byte = (byte << 1) | bits[i + j]
        out.append(byte)
    return bytes(out)


# DeepSeek reasoning notes:
# 1. Total possible states: p (~17 billion for 34-bit p)
# 2. Brute-force strategy: precompute or incremental
# 3. Matching strategy: compare generated HMACs against target
```

## Pattern: TOTP / HMAC Brute-Force

If the secret is exposed and only the 6-digit code is unknown:

```python
#!/usr/bin/env python3
import hmac
import hashlib

secret = b"EXTRACTED_SECRET"
target = "b2e6d3ac..."  # Lower-case hex

for code in range(1000000):
    msg = f"{code:06d}".encode()
    digest = hmac.new(secret, msg, hashlib.sha256).hexdigest()
    if digest == target:
        print(f"[+] CODE: {code:06d}")
        break
```

## Key Rule

For crypto: **minimize tool calls, maximize reasoning**. DeepSeek is better at
"think through the math" than "run this tool chain".
