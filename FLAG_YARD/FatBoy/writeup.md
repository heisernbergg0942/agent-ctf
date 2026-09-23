# FatBoy

## Category
Crypto

## Summary
A "captured network log" of 11 entries, each holding a base64 **X.509 RSA public key** and a hex
ciphertext, plus the site's odd helper:

```python
def padcrypt(idx, m, key):
    a, b, c_coef = 3*2**1024, 5*2**1024, 8*2**1024
    a += idx*2**1024 ; b += idx*4**1024 ; c_coef += idx*6**1024
    c = pow(a*m*m + b*m + c_coef, key.e, key.n)
```

All 11 entries encrypt the **same** message under `e = 5` with **different 1024-bit moduli**, so this
is a **Håstad broadcast attack with a quadratic padding**:

```
c_i = f_i(m)^5 (mod n_i),   f_i(x) = a_i x^2 + b_i x + cc_i      ->   h_i(m) = 0 (mod n_i), deg 10
```

CRT-combining the 11 degree-10 relations coefficient-wise gives `G(x)` with `G(m) ≡ 0 (mod N)`,
`N = ∏ n_i` (11 260 bits). Making `G` monic and taking the small root recovers `m` — the lattice
margin is enormous: `m` is ~2^552 while `N^(1/10) ~ 2^1126`.

## Steps
1. Parse each key: base64 → DER → walk the TLV tree
   `SEQUENCE { SEQUENCE{OID,NULL}, BIT STRING{00 || SEQUENCE{INTEGER n, INTEGER e}} }`
   (these are X.509 `SubjectPublicKeyInfo`, not bare PKCS#1). Confirm `e = 5` for all 11 and that the
   moduli are pairwise coprime (no shared-factor shortcut).
2. Build `h_i(x) = (a_i x^2 + b_i x + cc_i)^5 − c_i` with `idx = log position`.
3. CRT the relations coefficient-wise mod `N = ∏ n_i`; assert `gcd(leading_coeff, N) = 1`; scale to
   monic.
4. `small_roots(X=2**640, beta=1, epsilon=0.04)` — **ε must be explicit** (see pitfalls). Dimension
   ~31, found in ~4 min. One root, `m = 1007027709797335049695156669383551752421430053676444766660499428883357013568011580320621853010456930714007916348165483140778795929365639776974626581572327964035777904509`.
5. Decode: `b'DOWNLOAD YOUR FREE GAME HERE: FlagY{hastad_broadcast_in_the_big_2025?}'`.
6. Verify — the decisive test: `pow(f_i(m), 5, n_i) == c_i` for **every** one of the 11 entries → True.

## Reproduce
```bash
cd FLAG_YARD/FatBoy
# keys are in extracted/server_logs.json; the solver runs under Sage:
sage -c 'exec(open("/home/kali/Documents/CTF-SanBox/FLAG_YARD/FatBoy/solve_fatboy.sage").read())'
# diagnosis of the idx mapping + bound/epsilon sweep:
sage -c 'exec(open("/home/kali/Documents/CTF-SanBox/FLAG_YARD/FatBoy/diagnose_fatboy.sage").read())'
```
`solve_fatboy.sage` (single configuration, quick when ε is right) and `diagnose_fatboy.sage` (mapping
sweep + verification) are both in this directory.

**Fresh-rerun evidence** (both logs are in this directory):
* `verify_rerun.log` — shipped solver, `exit=0`: `small_roots -> 1 candidate(s)`,
  `re-encrypts with ALL 11 keys: True`, `[+] FLAG: FlagY{hastad_broadcast_in_the_big_2025?}`.
* `diag2.log` — the mapping-sweep run that first produced the same root (killed by SIGTERM only
  after the flag was already written, exit 143).

## Flag
```
FlagY{hastad_broadcast_in_the_big_2025?}
```

## Notes / pitfalls
* **`small_roots` with `beta=1` needs an explicit `epsilon`.** Sage's default `beta/8 = 0.125` makes
  the internal bound `X <= N^(1/d − 0.125)` **negative** for `d = 10`, so it returns 0 roots without
  any error. The pipeline was correct the whole time; only ε was missing.
* **Size the lattice deliberately.** Reachable bound `X <= N^(1/d − ε)`, dimension `~ d·m` with
  `m = ceil(β²/(d·ε))`. Here `N ~ 2^11260`, `d = 10`: `ε=0.04` ⇒ `X <= 2^788` at dimension ~31
  (~4 min); `ε=0.005` ⇒ dimension ~200 and effectively hours. Budget `X` from the real plaintext:
  the message here is 69 bytes = 552 bits, so an `X = 2^400` finds nothing.
* Don't queue a ladder of lattice sizes at once "just in case" — one bounded configuration, inspect,
  then escalate, and always write to a log file (piping to `tail` buffers everything until exit).
* **The `idx` parameter is the log position** (0..10). The log is reverse-chronological, so
  `timestamp_asc` is just the reversed order; the mapping was never the problem — verification on the
  original relations is what settles it (`pow(f_i(m), e, n_i) == c_i` for all i).
* Parsing trap: naive `SEQUENCE{INTEGER,INTEGER}` parsing of these keys fails with "expected INTEGER"
  because of the AlgorithmIdentifier and BIT STRING wrapper — walk the TLVs.
