# Moving On

## Category
Crypto

## Summary
The challenge hides a flag in the discrete logarithm of two points on a 96-bit elliptic curve,
encrypting the padded flag in 12-byte blocks: `Q_i = s_i · G` where `s_i = bytes_to_long(block_i)`.

The curve is **supersingular** (`#E = p + 1`, embedding degree 2), so the ECDLP of size ~2^54.4 in the
prime subgroup `L = 24171428442137419` can be transported into `GF(p²)ᵡ` with the **MOV / Weil pairing
attack**. Both blocks are then recovered by exploiting the *known plaintext structure* of the flag
(`FlagY{` prefix, `}` + PKCS#7 padding suffix) rather than by solving a full 2^54.4 DLP:

* block 1 — known 6-byte prefix, so the remaining 6 bytes form a bounded interval → interval BSGS (10.7 s);
* block 2 — the free region is the printable tail, and the padding pins the block's low bytes → the
  discrete-log residue mod `L` plus the padding structure leaves only a few thousand candidates, each
  verified on the curve.

The final trap: a pairing-based check (`g^s == h`) only verifies the exponent **modulo L**, not modulo the
group order, so it accepts wrong blocks. Candidates must be checked with real curve arithmetic (`s·G == Q`).

## Steps
1. **Read the challenge** (`extracted/chall.sage`) — curve `E: y² = x³ + A·x + B` over
   `p = 0x00e675aaef519c7bdfa7e9b6d5`, flag split into 12-byte blocks, each published as a point
   `s·G` (`probe_curve.sage`).
2. **Classify the curve** — `#E = p + 1` exactly, i.e. supersingular, embedding degree 2 (`probe_curve.sage`).
   Order factors `2 · 5 · 757 · 1627 · 239579 · L` with `L = 24171428442137419` (55-bit prime).
   ⇒ use the **MOV attack**: map both `G` and `Q_i` into `GF(p²)ᵡ` with the Weil pairing (`mov_setup.sage`).
3. **Fix the field representation** — Sage's `GF(p²)` uses modulus `x² + x + c`, i.e. `i² = −i + 3`
   (`ALPHA = p−1`, `BETA = 3`). Any C helper must use the same relation or nothing matches.
4. **Block 1** (`solve_movingon2.sage`) — flag starts with `FlagY{` (known), so
   `s1 = int(FlagY{)·2^48 + u` with `u < 2^48`; interval BSGS over `[0, 2^48)` of
   `(g^{2^48})^u = Q1-pairing · …` recovers `u` in 10.7 s (baby table 2^24, 3.2 GB).
   → `block 1 = b'FlagY{SuperS'`, verified `s1·G == Q1`.
5. **Block 2** — the free bytes are the tail characters, followed by `}` and PKCS#7 padding, so
   `s2 = V·256^k + r_p` where `V` is the `u = 11 − pad` printable characters and `r_p` is the known tail.
   * `fmitm.c` — meet-in-the-middle over the characters with byte-wise Horner (`w ← w^256 · base^c`),
     splitting `V = Vh·256^b + Vl` and tabulating the high half. Self-tested first on a synthetic block.
   * The MITM only gives `s2 mod L` (it works in the pairing group). Enumerating
     `s2 = r_p + 256^k·(W0 + t·L)` for each padding `p` and filtering on printable bytes leaves 2583
     candidates for `pad=1` (the maximum-length flag); each is then checked with **`s2·G == Q2`**,
     which is exact.
   → `pad = 1`, `block 2 = b'ingle_M0Vs}\x01'`, flag length 23.
6. **Verify** (`final_verify.sage` / `solve_block2_final.py`): `s1·G == Q1` ✓, `s2·G == Q2` ✓,
   PKCS#7 round-trip ✓, both blocks printable ✓.

## Reproduce
```bash
cd "FLAG_YARD/Moving On"
sage probe_curve.sage            # curve classification + order factors
sage solve_movingon2.sage        # block 1 (interval BSGS, ~11 s)
gcc -O3 -o fmitm fmitm.c -lgmp   # meet-in-the-middle over the tail characters
sage make_synth.sage             # self-test fixture (known block 2)
sage solve_block2_final.py       # residue enumeration + on-curve verification -> flag
```

## Flag
```
FlagY{SuperSingle_M0Vs}
```

## Notes / pitfalls
* **Verify on the curve, not in the pairing group.** `e(Q, T) = e(G, T)^s` only pins `s mod L`; it
  accepted a wrong block (`Td0WE(UI}` + padding) that the curve check rejected. This cost most of the
  session's compute — every "no match" from the mod-L side was meaningful only after a curve check.
* Enumerate the residue class, don't search the whole 2^54.4 DLP: with `s2 mod L` and the padding
  structure, `pad = 1` yields only ~5×10⁷ structured candidates and ~2.6×10³ printable ones.
* Field mismatch is fatal: Sage's `i² = −i + 3` vs. a C helper's assumed `i² = U` produced 1.1×10⁸
  distinguished points and zero matches before it was diagnosed.
* The 55-bit prime-order ECDLP itself is at the edge of feasibility; the structure shortcuts are what
  make the challenge solvable in minutes.
* Codex (a local CLI agent, given the pure-mathematics framing) independently reproduced the same
  discrete-log residue `s2 mod L = 17479345517791239`; the curve-level pinning and final flag were
  verified here.
