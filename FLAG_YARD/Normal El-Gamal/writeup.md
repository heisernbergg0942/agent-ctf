# Normal El-Gamal

## Category
Crypto

## Summary
ElGamal over an elliptic curve, with a **decryption oracle** that returns the plaintext *point*
`C2 − x·C1` for any submitted ciphertext (the service prints the flag ciphertext at startup, then
loops offering `enc(int)` and `dec(c1x,c1y,c2x,c2y)`).

Two guards try to stop the obvious win:

```python
if ct2 == ct or ct2[2] == ct[2] or ct2[3] == ct[3]:      # submitted C2 must differ from the flag's
    print("not that easy"); continue
if elgamal._point_to_int(decrypted_text) == bytes_to_long(FLAG):   # and must not decrypt to the flag
    print("not that easy"); continue
```

Both are dodged by **shifting C2 by a known curve point** `P`:

```
dec(C1_flag, C2_flag + P) = (C2_flag + P) − x·C1_flag = M_flag + P
```

so `M_flag = (returned point) − P`, and the plaintext is `x(M_flag) >> 8` — the challenge's mapper
builds points as `x = (m << 8) + ctr` with `ctr ∈ [0,256)`.

The wrinkle: **no curve parameters are printed** (`p, a, b` live in `secret.py`). They are recovered
from points harvested from the `enc` oracle, since every returned point lies on
`y² = x³ + a·x + b (mod p)`:

```
a·(x1 − x2) = (y1² − y2²) − (x1³ − x2³)      (mod p)
```

Eliminating `a` between two such equations yields a multiple of `p`; the gcd over several triples is
`p` itself. Then `a = v·u⁻¹ mod p`, `b = y1² − x1³ − a·x1 mod p`.

## Steps
1. Connect (TCP). The service prints `ct=(C1x, C1y, C2x, C2y)` for the padded flag — note there are
   no curve parameters in the banner.
2. Harvest curve points: each `1) enc(m)` call returns two valid points (`C1 = k·G`, `C2 = k·A + M(m)`),
   including the two flag points themselves. 14 points is plenty.
3. Recover the curve with the gcd-of-determinants trick above; validate by checking every harvested
   point satisfies `y² = x³ + a·x + b (mod p)`.
4. Submit `(C1_flag, C2_flag + P)` with `P = C1_flag` (any known point) — this passes both guards
   because the submitted `C2` differs from the flag's and the result is `M_flag + P ≠ M_flag`.
5. Subtract `P`, read `x >> 8`, `long_to_bytes` → flag.
6. Verify: the recovered flag point is on the curve, the plaintext has the `FlagY{...}` shape
   (32 hex chars), and a second run on a **fresh connection** (new `k`, new ciphertext, new oracle
   responses, same secret key) returns the identical flag.

## Reproduce
```bash
# against a live instance (FlagYard spins these up on demand; they expire in minutes)
python3 FLAG_YARD/Normal\ El-Gamal/solve_elgamal.py <host> <port>
```
Local self-test harness (attempted, **not validated** — kept as a starting point):
```bash
cd "FLAG_YARD/Normal El-Gamal"
sage test/make_secret.sage                       # 320-bit curve + known FLAG -> test/secret.py  [works]
cd test && cp ../extracted/challenge.sage .
socat TCP-LISTEN:5000,reuseaddr,fork EXEC:"/home/kali/.local/bin/sage challenge.sage",pty,stderr
python3 ../solve_elgamal.py 127.0.0.1 5000       # never produced a banner here
```
Why it did not work in this environment: `sage <file>.sage` exits in ~2 s with **no output at all**
(no banner, no traceback, empty stdout *and* stderr) — the ships-as-`.sage` path through this Sage
10.9 wrapper (micromamba-based, accepts only `[-c COMMAND] [file ...]`) silently does nothing here,
and `sage -python` / `sage -python -u` are rejected outright (`unrecognized arguments`). The
`secret.py` generation step itself worked. The solver was therefore validated against the **live
service instead — twice, on separate connections**, which is the stronger check.

`socat` notes if you do get it running: `EXEC` needs the **absolute** sage path (its exec PATH lacks
`~/.local/bin`, and a missing binary fails silently — your input just echoes back), and `pty` matters
because Python block-buffers on a pipe.

## Flag
```
FlagY{b61b008b50d45f41ebdd225084a62080}
```
(per-instance: this was live on `tcp.flagyard.com:20326`; FlagYard flags for this challenge are
generated per instance — the repo mirror records an older published flag being rejected.)

## Notes / pitfalls
* **Never reduce the differences modulo anything.** My first curve-recovery attempt used
  `u = (x1 - x2) % 10**400`, which destroys the multiple-of-`p` identity — exact integer arithmetic
  is required (`u` may legitimately be negative). Same trap in a sign slip: `a = v·u⁻¹`, not `−v·u⁻¹`.
* The guards are only *exact equality* checks. A single curve-point shift defeats both; no need to
  reason about torsion or the flag-check path.
* `dec` rejects invalid points (`E(coords)` raises) — you must submit genuine curve points, which the
  `enc` oracle hands out for free.
* Instance lifetime is the real constraint: solve in one session, and submit the flag while it is alive.
