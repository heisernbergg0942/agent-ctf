# Part I — First Round

This document consolidates every solved-challenge writeup from the CNCC 2026 First Round into a single normalized reference. It is built from the per-challenge `writeup.md` files kept beside each challenge folder under `FirstRound/`, supplemented by the two combined reports in `FirstRound/WriteUP/` for solved challenges that never got their own writeup file. All flags are preserved verbatim from the recorded artifacts. None of the remote services are live anymore, so every remote solve below is artifact-supported rather than freshly re-verified; each section says so explicitly. One FirstRound challenge — SivGech — is deliberately excluded from this compilation at the request of the team.

| # | Challenge | Category | Flag | Status |
|---|---|---|---|---|
| 1 | Apsara PhotoBomb | Crypto | `MPTC{n0nc3_r3u53_xor_b0th_ph0t0s_4nd_5ee_th3_4p54r4}` | verified solved |
| 2 | Curve Collapse | Crypto | `MPTC{my_fri3nd_15_n0t_4_g3n1u5}` | verified solved |
| 3 | DESRemix | Crypto | `MPTC{0t_m34n_s3cur3_p9_s3t_ultr4_s3cur3_:))))}` | probably solved but needs proof |
| 4 | Rainbow Box | Crypto | `MetaCTF{fly-bitpl4ne}` | probably solved but needs proof |
| 5 | Twin Polaroids | Crypto | `MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}` | probably solved but needs proof |
| 6 | ICMP Industries | Web | `flag:sneaky_submission` | probably solved but needs proof |
| 7 | NOSQL-INjection | Web | `MPTC{mforst3r1ng_n0sql_1nj3ct10n_in_2026_97745cd52}` | probably solved but needs proof |
| 8 | OVERCLOCK / YamalBio | Web | `MPTC{Y_que_fue_no_hiciste_na}` | probably solved but needs proof |
| 9 | Talk to me babe | Web | `MPTC{N0_talk_to_me_you_read_my_m1nd_77b794d259}` | probably solved but needs proof |
| 10 | Angry Employee | Web | `MPTC{y0u_d3s3rve_1t_4_firing_m3}` | probably solved but needs proof |
| 11 | Can see, Can't have | Web | `MPTC{1_c@n_g3t_4nyth1ng_w1th_SST1}` | probably solved but needs proof |
| 12 | Claw | PWN | `MPTC{th3_cl4w_w4s_r1gg3d_4ll_4l0ng_gg}` | probably solved but needs proof |
| 13 | Off the Record | PWN | `MPTC{th3_1nt3rn_15_n0t_g3tt1ng_4_r41s3}` | probably solved but needs proof |
| 14 | PressF | PWN | `MPTC{n0th1ng_3v3r_g03s_wr0ng_unt1l_1t_d035_F}` | probably solved but needs proof |
| 15 | Senpai Notice Me | PWN | `MPTC{n0t1c3d_m3_f1n4lly!!}` | verified solved |
| 16 | SpeedRun | PWN | `MPTC{sw34ty_p4lms_fr4m3_p3rf3ct_n3w_pb}` | probably solved but needs proof |
| 17 | Death Note | Reverse | `MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}` | verified solved |
| 18 | Never Gonna | Reverse | `MPTC{n3v3r_g0nn4_g1v3_y0u_up}` | verified solved |
| 19 | Stonks | Reverse | `MPTC{d1am0nd_h4nds_2_th3_m00n}` | verified solved |
| 20 | ZaWarudo | Reverse | `MPTC{n0t_3v3n_za_warudo_st0pp3d_u}` | probably solved but needs proof |
| 21 | ClickFix | Forensics | `MPTC{s0van_p4ss3d_hum4n_v3r1fy_but_g0t_p0w3rsh3ll_3x3cut3d_job_zin}` | probably solved but needs proof |
| 22 | Cake | Forensics | `MPTC{m4cr0_l4y3r_c4k3_1ns1d3_w0rd_d0cum3nt}` | probably solved but needs proof |
| 23 | Ghost Command Level 2 | Team Work | `MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}` | verified solved |
| 24 | Trakoun Financial Incident (TakeumFinancialTicket) | Team Work | `MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}` | verified solved |

![Platform solves on June 27, 2026](evidence/FirstRound/overview/platform-solves-2026-06-27.png)

*CTF platform solve list captured on June 27, 2026 — corroborates solve times and point values for a subset of the challenges documented below.*

---

title: "Apsara PhotoBomb"
ctf: "CNCC 2026 — First Round"
date: 2026-08-17
category: Crypto
difficulty: unknown
points: null
flag_format: "MPTC{...}"
author: "unknown"
verification_status: "verified solved"
---

# Apsara PhotoBomb

## 1. What the challenge actually is

A crypto/steganography hybrid built around encrypted raw RGB image frames. The frames were encrypted with a stream cipher in CTR mode, and the keystream material is reused between pairs of frames — the classic two-time-pad mistake, but applied to photographs instead of text. Because raw RGB frames are highly structured, XORing two ciphertexts that share a keystream cancels the keystream and leaves a *visual* XOR of the two plaintext frames, which is still readable. The flag itself is hidden one layer deeper: rendered as a 5x7 bitmap font in the red-channel LSB of each frame's footer.

## 2. Initial inspection and reconnaissance

The challenge folder holds several encrypted "roll" files (`roll_01.enc`, `roll_03.enc`, `roll_05.enc`, `roll_07.enc`, ...). The starting move was to look for repeated dimensions, repeated counters, or a known flag marker in raw XOR output between pairs of encrypted frames.

## 3. Important observations

- A direct search for the expected flag prefix inside single ciphertexts and simple decrypted-looking byte streams produced nothing.
- Paired frames share dimensions: the pairs of interest decode at `480x640` (rolls 01/03) and `400x768` (rolls 05/07).
- XORing a matching pair cancels the keystream and leaves a human-inspectable image; the footer rows of those images carry the flag chunks as a red-channel LSB bitmap font.

## 4. A meaningful wrong turn or pivot

The pivot was recognizing CTR keystream reuse as the intended weakness. Searching individual ciphertexts for `MPTC{` was a dead end; the useful signal only appears once two same-keystream frames are XORed together.

## 5. Vulnerability or weakness

CTR-mode keystream reuse across multiple encrypted frames (nonce/keystream reuse). XOR of two ciphertexts equals XOR of the two plaintexts, destroying confidentiality without recovering the key.

## 6. Exploitation or flag-recovery process

1. XOR `roll_01.enc` with `roll_03.enc`.
2. Interpret the result in the second frame's dimensions, `480x640`.
3. Read the red-channel LSB footer for the first flag chunk.
4. XOR `roll_05.enc` with `roll_07.enc`.
5. Interpret the result in the second frame's dimensions, `400x768`.
6. Read the red-channel LSB footer for the second chunk; the two chunks join into the full flag.

## 7. Proof and final flag

The solver wrote the XOR images to disk and printed the flag on rerun during the 2026-06-28 verification pass:

```text
MPTC{n0nc3_r3u53_xor_b0th_ph0t0s_4nd_5ee_th3_4p54r4}
```

## 8. Complete attack/recovery chain

```
encrypted rolls -> pair frames by shared dimensions -> XOR ciphertext pair (keystream cancels)
    -> render visual XOR at known dimensions -> read red-channel LSB footer (5x7 bitmap font)
    -> join two chunks -> flag
```

## 9. Reproduction

```bash
python3 FirstRound/Crypto/AquaraPhotoBomb/solve.py
```

## 10. Tools used

- `python3` (custom `solve.py` performing frame XOR and LSB footer decoding)

## 12. Verification notes

Verified solved by rerun on 2026-06-28 per `FirstRound/WriteUP/verification_status_2026-06-28.md`: the solver wrote the XOR images and printed the flag locally. The remaining claims in this section are artifact-supported by `FirstRound/Crypto/AquaraPhotoBomb/writeup.md`; no remote target is involved.



---

title: "Curve Collapse"
ctf: "CNCC 2026 — First Round"
date: 2026-08-17
category: Crypto
difficulty: unknown
points: null
flag_format: "MPTC{...}"
author: "unknown"
verification_status: "verified solved"
---

# Curve Collapse

## 1. What the challenge actually is

A discrete-log challenge on a genus-2 hyperelliptic curve that looks hard until the curve's special structure is noticed. The given curve is `y^2 = f(x)` with `deg(f) = 6`, and the challenge data provides a generator divisor `G`, a target divisor `Q` (in Mumford representation), and encrypted flag material. A naive Jacobian DLP attack is not practical — the solve depends on transforming the curve into a form where it collapses onto elliptic quotients.

## 2. Initial inspection and reconnaissance

The starting point was parsing the curve parameters, generator divisor, target divisor, and the encrypted flag values from the challenge data, and assessing the DLP directly.

## 3. Important observations

- Treating the genus-2 Jacobian as a generic hard DLP is not practical.
- After shifting `x` by a constant `c`, the defining polynomial takes the special form:

```text
f(x + c) = 1 + A*x^6
```

- That special form collapses the Jacobian through two elliptic quotient curves:

```text
E1: Y^2 = A*X^3 + 1
E2: Y^2 = X^3 + A
```

- The group order on these quotients is `p + 1`, which is smooth — so Pohlig-Hellman applies.

## 4. A meaningful wrong turn or pivot

The pivot was the coordinate shift by `c`: once `f` becomes `1 + A*x^6`, the genus-2 problem splits into two tractable elliptic-curve DLPs instead of one intractable Jacobian DLP.

## 5. Vulnerability or weakness

Special-form hyperelliptic curve (`1 + A*x^6`) whose Jacobian is isogenous to a product of elliptic curves with smooth group order — the DLP reduces to two easy Pohlig-Hellman computations.

## 6. Exploitation or flag-recovery process

1. Parse the Mumford divisors `G` and `Q`.
2. Shift the curve by `c`.
3. Map `G` and `Q` to the two elliptic quotients.
4. Solve both elliptic-curve DLPs with Pohlig-Hellman.
5. Combine the two residues with CRT.
6. Try the CRT representatives below `p`; the second one decrypts the XOR stream keyed by `SHA256(str(secret))`, revealing the flag.

## 7. Proof and final flag

Solver output on the 2026-06-28 verification rerun (recovered `k1`, `k2`, and `secret`):

```text
[+] FLAG: MPTC{my_fri3nd_15_n0t_4_g3n1u5}
```

## 8. Complete attack/recovery chain

```
genus-2 curve -> shift x by c -> f = 1 + A*x^6 -> split into elliptic quotients E1, E2
    -> smooth order p+1 -> Pohlig-Hellman on both quotients -> CRT combine
    -> secret -> SHA256 XOR-stream decrypt -> flag
```

## 9. Reproduction

```bash
python3 FirstRound/Crypto/CurveCollapse/solve.py
```

## 10. Tools used

- `python3` with Sage-style number theory (Pohlig-Hellman, CRT) inside `solve.py`

## 12. Verification notes

Verified solved by rerun on 2026-06-28: the solver recovered `k1`, `k2`, `secret` and printed the flag (see `FirstRound/WriteUP/verification_status_2026-06-28.md`). Everything else here is artifact-supported by `FirstRound/Crypto/CurveCollapse/writeup.md`; no remote target was involved.


---

title: "DESRemix"
ctf: "CNCC 2026 — First Round"
date: 2026-08-17
category: Crypto
difficulty: unknown
points: null
flag_format: "MPTC{...}"
author: "unknown"
verification_status: "probably solved but needs proof"
---

# DESRemix

## 1. What the challenge actually is

A DES-themed crypto challenge ("remix") where the final recovered plaintext is the flag. That is the honest limit of what the workspace records: the challenge folder contains only the recovered `flag.txt` and a short writeup — no original challenge files and no solve script survive.

## 3. Important observations

- The folder holds the final recovered `flag.txt` but no solver or challenge material, so the individual DES steps cannot be reconstructed cleanly from local evidence.
- The combined solved-challenges report explicitly chose to document the verified recovered artifact rather than invent the missing details.

## 7. Proof and final flag

Stored recovered artifact (`FirstRound/Crypto/DESRemix/flag.txt`):

```text
MPTC{0t_m34n_s3cur3_p9_s3t_ultr4_s3cur3_:))))}
```

## 9. Reproduction

```bash
cat FirstRound/Crypto/DESRemix/flag.txt
```

## 12. Verification notes

Artifact-verified only. Per `FirstRound/WriteUP/verification_status_2026-06-28.md`, `Crypto/DESRemix/flag.txt` and `writeup.md` exist but there is no original challenge file or solve script in the folder, and no rerun is possible. The flag is recorded as the solved artifact; the solve path itself is undocumented.


---

title: "Rainbow Box"
ctf: "CNCC 2026 — First Round"
date: 2026-08-17
category: Crypto
difficulty: unknown
points: null
flag_format: "MPTC{...}"
author: "unknown"
verification_status: "probably solved but needs proof"
---

# Rainbow Box

## 1. What the challenge actually is

An image challenge where the obvious approach — visual steganography on the final rendered RGB image of `rainbow_box.png` — yields nothing. The challenge clue points at image *planes*: each RGB bitplane contains one noisy character, and denoising the bitplanes reveals the flag characters in RGB channel/bit order.

## 3. Important observations

- Splitting the PNG into its 24 RGB bitplanes and denoising each (blur/autocontrast to suppress random pixel noise) reveals one hidden glyph per plane.
- Reading the non-noise planes in order gives:
  - `R0-R6`: `MetaCTF`
  - `G0-G6`: `{fly-bi`
  - `B0-B6`: `tpl4ne}`
- `R7`, `G7`, and `B7` are filler/noise planes.

## 6. Exploitation or flag-recovery process

1. Download `rainbow_box.png`.
2. Split the image into RGB bitplanes.
3. Blur/autocontrast each bitplane to suppress random pixel noise and reveal the hidden glyph.
4. Read the planes in channel/bit order and concatenate.

## 7. Proof and final flag

Expected solver output recorded in the writeup:

```text
[+] FLAG: MetaCTF{fly-bitpl4ne}
```

The script also writes `bitplane_proof_sheet.png` showing the denoised bitplanes.

```text
MetaCTF{fly-bitpl4ne}
```

## 8. Complete attack/recovery chain

```
rainbow_box.png -> split into 24 RGB bitplanes -> denoise each plane -> read glyphs R0-6/G0-6/B0-6
    -> concatenate in order -> flag
```

## 9. Reproduction

```bash
python3 FirstRound/Crypto/RainbowBox/solve.py
```

## 10. Tools used

- `python3` (custom bitplane split/denoise script, `solve.py`)

## 12. Verification notes

Artifact-supported only, and with an important honesty caveat: the recorded flag is `MetaCTF{fly-bitpl4ne}`, **not** the CNCC `MPTC{...}` format — this challenge bundle appears to originate from a different event, and the flag is preserved verbatim from `FirstRound/Crypto/RainbowBox/writeup.md` rather than normalized. The challenge does not appear in the 2026-06-28 verification rerun list, and the remote source of the PNG is long gone, so no fresh verification was performed.


---

title: "Twin Polaroids"
ctf: "CNCC 2026 — First Round"
date: 2026-08-17
category: Crypto
difficulty: unknown
points: null
flag_format: "MPTC{...}"
author: "unknown"
verification_status: "probably solved but needs proof"
---

# Twin Polaroids

## 1. What the challenge actually is

A layered crypto challenge combining RSA and AES-CTR, with a second RSA layer hidden inside the decrypted payload. The challenge provides RSA values, AES-CTR parameters, image dimensions, and helper scripts. The endgame: recover an RSA prime from a leaked high half, decrypt an AES key, decrypt an image payload, and then break three low-exponent RSA ciphertexts found in the plaintext tail.

## 2. Initial inspection and reconnaissance

The inspection covered `output.txt`, the RSA values, AES-CTR parameters, image dimensions, and the provided Sage/Python solvers in the challenge folder.

## 3. Important observations

- The plain Python helper in `dist/solve.py` treats the hint directly as a private exponent and fails with an integer-size error — that path is wrong.
- The root `flag.txt` was stale: it contained the ClickFix flag, not this challenge's crypto flag. The real artifact is `dist/flag.txt`.
- The hint is the **high half of a prime**, which is exactly the setting Coppersmith's theorem is built for.

## 4. A meaningful wrong turn or pivot

Two pivots, both documented: abandoning the Python helper that misread the hint as a private exponent, and discarding the stale root `flag.txt` in favor of the Sage solver path (`solve.sage`).

## 5. Vulnerability or weakness

- RSA with a leaked high half of a prime → Coppersmith small-roots recovery of the full prime.
- Low public exponent (`e = 3`) with the same message encrypted under three different moduli → Hastad broadcast attack via CRT plus an integer cube root.

## 6. Exploitation or flag-recovery process

1. Coppersmith recovers the RSA prime from its leaked high half.
2. RSA decryption recovers the AES key.
3. AES-CTR decrypts the image payload.
4. The decrypted tail contains three low-exponent RSA ciphertexts of the same message.
5. Hastad CRT combines them; an integer cube root recovers the flag.

## 7. Proof and final flag

Stored solved artifact (`FirstRound/Crypto/TwinPolaroids/dist/flag.txt`):

```text
MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}
```

## 8. Complete attack/recovery chain

```
leaked prime high half -> Coppersmith -> full prime -> RSA decrypt -> AES key
    -> AES-CTR decrypt image payload -> tail holds 3 x RSA(e=3) ciphertexts
    -> Hastad CRT + integer cube root -> flag
```

## 9. Reproduction

```bash
sage FirstRound/Crypto/TwinPolaroids/solve.sage
```

The stored solved artifact:

```bash
cat FirstRound/Crypto/TwinPolaroids/dist/flag.txt
```

## 10. Tools used

- `sage` (Coppersmith small roots, CRT, integer roots)
- `python3` helper scripts in the challenge folder

## 12. Verification notes

Artifact/writeup verified per `FirstRound/WriteUP/verification_status_2026-06-28.md`: the existing flag is `MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}`, but the Sage solver was **not** rerun in that pass (Sage-dependent), so this is "probably solved but needs proof." The stale root `flag.txt` caveat above comes from the combined report and is worth respecting if the folder is revisited.
