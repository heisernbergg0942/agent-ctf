# P_CRYPTO — Disk 1331

## Category
Crypto / Stream-cipher key (keystream) reuse

## Summary
The WARDEN "disk" page is a Commodore‑64/1541 themed file listing. It exposes
two raw intercepts taken on the same circuit under the **same scrambler key**
(`XMIT.A` = `C1`, `XMIT.B` = `C2`), a `SCRAMBLER` note saying the session key is
not on disk, a sealed token (`SEALED`, "XOR under tonight's session key, same
key as the intercepts"), and the superseded key `KEY.OLD` (`SK-0009-4ADF`).

Because the same keystream is reused, `C1 XOR C2 = P1 XOR P2` (two‑time pad):
the key cancels. Crib‑dragging a plausible radio header against this XOR
recovers both plaintexts and therefore the **keystream**, which then unseals
`SEALED` to yield the clearance token.

Decoys on the page:
- HTML comment flag `flag{k3y_r3us3_c0nf1rm3d}` (stale, "not re-checked").
- `FRAME` screen renders `FLAG: PAINTTHESCREEN` — a lie ("THE SCREEN FRAME LIES"
  appears in the recovered intercept text).
- Decrypting `SEALED` with the superseded `KEY.OLD` gives the planted hint
  `STALEKEYDERIVED`, not the token.

## Steps
1. Extract the arrays `C1`, `C2`, `SEALED`, `KEYOLD` from the page.
2. Compute `X = C1 XOR C2`. Because the plaintexts are C64 screen codes
   (A‑Z = 1..26, space = 32, digits = 48..57), `X` is the XOR of two English
   messages.
3. Crib both messages. Recovered headers:
   - `P1 = "NIGHT DESK INTERCEPT 0009   OUTBOUND FROM WARDEN AGAIN ..."`
   - `P2 = "DIRECTORATE OPS BULLETIN TO ALL CHANNEL WATCH OFFICERS ..."`
   The remaining narrative (recovered with an n‑gram beam over the two‑time pad)
   says the token is sealed and warns "NEVER REUSE A SESSION KEY".
4. Recover the session **keystream**: `K[i] = C1[i] XOR P1[i]` for the known
   prefix (40 bytes is enough for the token).
5. Unseal: `token = SEALED XOR K`. Result (screen codes):
   `P41NT_4710D46C74` → `flag{p41nt_4710d46c74}`.

The stale key gives `SEALED XOR KEYOLD = "STALEKEYDERIVED"` — a hint that the
real (derived) key must be used, not the retained old key.

## Reproduce
```bash
python3 GovWare2026/P_CRYPTO/solve.py GovWare2026/P_CRYPTO/disk_1331.html
```

Output:
```
[*] intercept keystream K[:16] = [43, 48, 135, 155, 159, 247, 123, 147, 2, 13, 237, 43, 87, 4, 240, 18]
[*] decoy plaintext under KEY.OLD : 'STALEKEYDERIVED'
[*] clearance token               : 'P41NT_4710D46C74'
[+] FLAG: flag{p41nt_4710d46c74}
```

Note: the token is stored uppercase as C64 screen codes; the platform flag
format (cf. the other WARDEN flags) is lowercase `flag{leet_phrase_10hex}`.

## Flag
`flag{p41nt_4710d46c74}`
