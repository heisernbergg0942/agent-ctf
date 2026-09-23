# celestial order

## Category
Crypto

## Summary
A live service (`protocol: tcp`, internalPort 5000, challenge `df8fd66c-1e75-446b-8463-976b62d48043`)
running pyca/ed25519 with **two deliberate modifications**. Both matter, and they only work
together.

**Diff against the original:**
```python
# 1) the hash
- def H(m):
-     return hashlib.sha512(m).digest()
+ def H(m):
+     out = bytes()
+     for i in range(4):
+         out += hashlib.md5(m + bytes([i])).digest()
+     return out

# 2) the nonce input order, inside signature_unsafe
- r = Hint(bytes([h[j] for j in range(b // 8, b // 4)]) + m)      # prefix || m
+ r = Hint(m + intlist2bytes([indexbytes(h, j) for j in range(b // 8, b // 4)]))   # m || prefix
```

The service hands out signatures on any message **except** `b'gimme the flag'`, and prints the
flag when given a valid signature on that message.

**Why it breaks.** Ed25519's nonce is `r = H(secret_prefix || m)`; the swap makes the
attacker-controlled message come **first**, so the message *starts* the hash input. MD5 is
Merkle–Damgård, so a known MD5 collision pair placed at offset 0 leaves the internal state
identical for both members, and **every suffix — including the 32 secret bytes — then hashes
identically**:

```
md5(X || S) == md5(X' || S)   for every S, when (X, X') is a collision pair
```

So two *different* messages get the **same nonce** `r`. With `S = r + H(R||A||m)·a (mod l)`:

```
S1 - S2 = (c1 - c2)·a  (mod l)      =>      a = (S1 - S2)·(c1 - c2)^-1 mod l
```

The private scalar falls out, and any message can then be signed. Swapping the hash to MD5 is what
makes collisions usable; swapping the argument order is what puts the colliding blocks *before* the
secret instead of after it. Neither alone would do it.

## Steps
1. Fetch an IV-based MD5 collision pair (fastcoll output; here `examples/fastcoll1.bin` /
   `fastcoll2.bin` from the corkami/collisions repo — 192 bytes each, differing in 6 bytes).
2. Confirm the property that matters: `H(X || S) == H(X' || S)` for a *secret* suffix too.
3. Ask the service to sign both `X` and `X'` (both are legal — only the target message is refused).
4. Check `R1 == R2`: the nonces collided. Recover `a = (S1 - S2)·(c1 - c2)^-1 mod l`.
5. Self-test the scalar: forge a signature on a fresh message and verify it locally.
6. Forge the target: pick `r = 1`, `R = B`, `h = H(R||A||MESSAGE)`, `S = r + h·a mod l`, submit.

## Reproduce
```bash
cd "FLAG_YARD/celestial order"
python3 solve.py --local              # spawns the shipped server with a dummy flag; proves the forgery
python3 solve.py <host> <port>        # live instance
```

Local run against the unmodified server:
```
[*] pk = a95361d892035dc08e9c27cb31193a7b5afd07e15a70b4cc5306431ca59c0cd5
[*] colliding messages: 192 bytes each, differing in 6 bytes
[*] R1 == R2 (the nonces collided): True
[*] private scalar recovered: a mod l = 1541472439826060388104980308226563372010268839114385654409550251660472286573
[*] scalar self-test: forged a signature on a fresh message, it verifies
[+] server response: FlagY{local_dummy_flag}
```

## Verification
* `md5(X) == md5(X')` and `H(X) == H(X')` asserted before use, plus
  `H(X || 32-byte-secret) == H(X' || 32-byte-secret)` — the property the attack actually needs.
* **`R1 == R2`** on the two oracle signatures: direct evidence the collision reached the nonce
  through the secret prefix (this is the step that could silently fail if the pair were for the
  wrong starting state).
* The recovered scalar was used to sign an *unrelated* fresh message and `checkvalid` accepted it —
  proving the scalar is the real one, not a coincidental value.
* The forged target signature passes `checkvalid` locally, and the server printed its flag.

## Live run
```
$ python3 solve.py tcp.flagyard.com 22446
[*] pk = b65149423c15e7ac621ab28c4447ebd0f391d4be6fe90cd3539783b13b930958
[*] colliding messages: 192 bytes each, differing in 6 bytes
[*] R1 == R2 (the nonces collided): True
[*] private scalar recovered: a mod l = 6693366408105129394019456179516601355026173494311448156655021648506791540023
[*] scalar self-test: forged a signature on a fresh message, it verifies
[*] forged signature verifies locally; submitting
[+] server response: FlagY{d80917ef064243a6fc75c20f55cb0452}
```

The live instance had a *different* random key and yielded a *different* recovered scalar than the
local dummy run, so this is a genuine forgery against the service rather than a replay. The service
is a plain `flag.txt`, so the flag is static — which is why it also matches the mirror's record.

## Flag
FlagY{d80917ef064243a6fc75c20f55cb0452}
