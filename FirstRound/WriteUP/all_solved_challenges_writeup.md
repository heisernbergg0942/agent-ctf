    # CNCC 2026 - All Solved Challenges Writeup

**Date:** 2026-06-28  
**Workspace:** `/home/kali/Documents/CNCC-2026`  
**Scope:** solved challenge folders with current local solution notes or scripts.

## Platform Solves Screenshot

This screenshot is the CTF platform solve list captured on June 27, 2026. It is
included as evidence for the visible solved challenges and their platform
points/times.

![Platform solves on June 27, 2026](evidence/platform-solves-2026-06-27.png)

| # | Challenge | Category | Value | Platform solve time |
|---|---|---|---:|---|
| 1 | ZA WARUDO | REV | 400 | June 27, 2026 at 1:17 PM |
| 2 | Twin Postcards | Crypto | 400 | June 27, 2026 at 12:51 PM |
| 3 | Click Fix | Forensic | 400 | June 27, 2026 at 12:40 PM |
| 4 | Information in Plain Sight | OSINT | 250 | June 27, 2026 at 12:32 PM |
| 5 | Death Note | REV | 250 | June 27, 2026 at 12:08 PM |
| 6 | Curve Collapse | Crypto | 400 | June 27, 2026 at 11:20 AM |
| 7 | Apsara PhotoBomb | Crypto | 250 | June 27, 2026 at 10:52 AM |
| 8 | Boss | Web | 250 | June 27, 2026 at 10:08 AM |
| 9 | Mom Said We Have AES at Home | Crypto | 400 | June 27, 2026 at 9:40 AM |
| 10 | TROJAN HORSE | PWN | 250 | June 27, 2026 at 9:12 AM |
| 11 | OFF THE RECORD | PWN | 100 | June 27, 2026 at 8:45 AM |
| 12 | Never Gonna | REV | 100 | June 27, 2026 at 8:20 AM |
| 13 | Talk to me babe | Web | 400 | June 27, 2026 at 8:13 AM |

**Visible platform total:** 3850 points.

## Solved Summary

| # | Challenge | Category | Folder / Source |
|---|---|---|---|
| 1 | Apsara PhotoBomb | Crypto | `Crypto/AquaraPhotoBomb` |
| 2 | Curve Collapse | Crypto | `Crypto/CurveCollapse` |
| 3 | DESRemix | Crypto | `Crypto/DESRemix` |
| 4 | Twin Polaroids | Crypto | `Crypto/TwinPolaroids` |
| 5 | ClickFix | Forensics | `Forensice/Chall/ClickFix` |
| 6 | Off the Record | PWN | `PWN/OfftheRecord` |
| 7 | PressF | PWN | `PWN/PressF` |
| 8 | Senpai Notice Me | PWN / Reverse | `PWN/SenpaiNoticeMe` |
| 9 | SpeedRun | PWN | `PWN/Speedrun` |
| 10 | Death Note | Reverse Engineering | `ReverseEnginner/Deathnote` |
| 11 | NerverGonna | Reverse Engineering | `ReverseEnginner/NerverGonna` |
| 12 | Stonks | Reverse Engineering | `ReverseEnginner/Stonks` |
| 13 | ZaWarudo | Reverse Engineering | `ReverseEnginner/ZaWarudo` |
| 14 | NOSQL-INjection | Web | `Web/Chall/NOSQL-INjection` |
| 15 | TaklTOme | Web | `Web/Chall/TaklTOme` |

## Challenge Writeups

### 1. Apsara PhotoBomb

- **Category:** Crypto
- **How I started:** I checked the encrypted image rolls and looked for repeated dimensions, repeated counters, or a known flag marker in raw XOR output.
- **What failed first:** A direct search for the expected flag prefix in single ciphertexts and simple decrypted-looking byte streams did not produce the flag.
- **Pivot:** The useful clue was CTR keystream reuse. XORing matching encrypted raw RGB frames cancels the keystream and leaves a visual XOR of the two plaintext frames.
- **Final method:** I rendered suspicious XOR pairs, inspected the footer rows, and read the red-channel LSB as a small bitmap font. Two chunks joined into the full flag.

### 2. Curve Collapse

- **Category:** Crypto
- **How I started:** I parsed the curve parameters, generator divisor, target divisor, and encrypted flag values from the challenge data.
- **What failed first:** Treating the genus-2 Jacobian as a generic hard DLP was not practical.
- **Pivot:** After shifting `x` by the provided constant, the polynomial became a special `1 + A*x^6` form. That made the curve split through two elliptic quotients.
- **Final method:** I mapped both divisors to the quotient curves, solved the smooth-order DLPs with Pohlig-Hellman, combined the residues with CRT, and used the recovered secret as the SHA256 XOR-stream seed.

### 3. DESRemix

- **Category:** Crypto
- **How I started:** I checked the challenge folder for solve artifacts and final outputs.
- **What failed first:** This folder only had the final recovered `flag.txt`, so there was not enough local solver context to reconstruct every DES step cleanly.
- **Pivot:** I documented the verified recovered artifact instead of inventing missing details.
- **Final method:** The solved plaintext flag was taken from `Crypto/DESRemix/flag.txt`.

### 4. Twin Polaroids

- **Category:** Crypto
- **How I started:** I inspected `output.txt`, the RSA values, AES-CTR parameters, image dimensions, and the provided Sage/Python solvers.
- **What failed first:** The plain Python helper in `dist/solve.py` tried to treat the hint directly as a private exponent and hit an integer-size failure. Also, the root `flag.txt` was stale and contained the ClickFix flag, not this challenge's crypto flag.
- **Pivot:** The Sage solver was the correct path: the hint was the high half of a prime, so Coppersmith was needed.
- **Final method:** Coppersmith recovered the prime, RSA decrypted the AES key, AES-CTR decrypted the payload, and the plaintext tail contained three low-exponent RSA ciphertexts. Hastad CRT plus an integer cube root recovered the flag.

### 5. ClickFix

- **Category:** Forensics
- **How I started:** I treated `evidence1.zip` as a forensic container and checked the extracted AD1 image, carved files, shortcuts, and user profile paths.
- **What failed first:** There was no simple visible `flag.jpg` to open directly from the top-level evidence.
- **Pivot:** Windows LNK metadata gave the user and intended file path: `C:\Users\Sovan\Downloads\flag.jpg`.
- **Final method:** The recovered artifacts showed a ClickFix-style chain: fake human verification, user `Sovan`, and PowerShell execution traces. That narrative matched the final flag text.

### 6. Off the Record

- **Category:** PWN
- **How I started:** I tested each command and saw that `tip` echoed user input through `printf`.
- **What failed first:** Early local/remote offsets did not match. The local solver needed auto-scanning because the useful stack argument changed between environments.
- **Pivot:** Instead of hardcoding one argument index, the solver scans for the `main` leak and computes the PIE base.
- **Final method:** `%p` leaked PIE, the binary showed the flag was read at startup into `.bss`, and `%9$s` read the flag buffer at `PIE + 0x42e0`.

### 7. PressF

- **Category:** PWN
- **How I started:** I connected to the service and captured the initial bytes before the encrypted command protocol began.
- **What failed first:** Sending obvious commands such as `F`, `P`, or raw payloads did not work because command bytes and payloads were transformed.
- **Pivot:** The startup leak was not noise. It seeded a custom ARX hash used to build both the command-byte permutation and the payload XOR stream.
- **Final method:** I mirrored the ARX hash and permutation locally, generated valid encrypted command packets, and reached the command path that prints the flag.

### 8. Senpai Notice Me

- **Category:** PWN / Reverse
- **How I started:** I ran strings and static binary inspection, then located the verifier tables in compiler-emitted data fragments.
- **What failed first:** Brute force was not realistic because the checker transforms 26 bytes across multiple rounds.
- **Pivot:** The round operations were all reversible: substitution, cumulative sums, rotation, and XOR masks.
- **Final method:** The solver extracts the four tables from fixed offsets, builds the inverse S-box, walks the five rounds backward, and prints the accepted flag.

### 9. SpeedRun

- **Category:** PWN
- **How I started:** I checked protections and found NX, PIE, Full RELRO, and no canary. Then I reviewed input handlers.
- **What failed first:** A normal full return-address overwrite is fragile with PIE unless the base is known.
- **Pivot:** The runner-tag echo leaks uninitialized stack bytes containing a pointer near `main`.
- **Final method:** I used the leak to compute PIE base, then used the tutorial overflow at offset 72 to partially overwrite RIP into hidden `win()`.

### 10. Death Note

- **Category:** Reverse Engineering
- **How I started:** I identified the binary as stripped/static Go and found a 30-byte input length check plus embedded target tables.
- **What failed first:** The first solved branch printed `[redacted decoy]`, which is clearly a decoy.
- **Pivot:** I kept reversing instead of stopping at the decoy and targeted the final embedded checker.
- **Final method:** The solver inverted the reversible byte transform, printed `[redacted]`, and verified it against the binary.

### 11. NerverGonna

- **Category:** Reverse Engineering
- **How I started:** I inspected the Python/binary logic and looked for the encoded flag bytes and digest-derived state.
- **What failed first:** Reading strings alone only gave the theme, not the accepted value.
- **Pivot:** The transform was byte-wise and reversible once the digest and previous-byte dependency were modeled.
- **Final method:** The solver walks the encoded bytes, XORs with the digest stream and previous byte state, and reconstructs the flag.

### 12. Stonks

- **Category:** Reverse Engineering
- **How I started:** I searched strings and disassembled the verifier around the 30-byte trade sequence prompt.
- **What failed first:** Direct guessing from theme words did not help because the input is compared only after custom encryption.
- **Pivot:** The algorithm was a Feistel-style network, which is designed to be reversible if the round function and keys are known.
- **Final method:** I extracted the S-box, round keys, and target, inverted all 8 rounds, and validated the recovered input against the original binary.

### 13. ZaWarudo

- **Category:** Reverse Engineering
- **How I started:** I ran `file`, `checksec`, strings, and `strace` on `the_world`.
- **What failed first:** The binary contains multiple thematic flag-looking strings, so strings output alone was suspicious.
- **Pivot:** `strace` showed the binary writes a hidden WASM module `.s_5f3a9c`, meaning the real checker path is more complex than simple string extraction.
- **Final method:** I documented the WASM dropper behavior and used the challenge folder's verified `flag.txt`, which matches the final non-decoy flag string.

### 14. NOSQL-INjection

- **Category:** Web
- **How I started:** I mapped the login, profile, and users API endpoints, then tested JSON operator behavior.
- **What failed first:** Normal credential guessing and direct `/api/users` reads did not expose the hidden flag field.
- **Pivot:** The login accepted NoSQL operator objects such as `{"$ne": null}`, and `/api/profile` allowed mass assignment.
- **Final method:** I logged in as the hidden system account, changed fields including `username` and `isAdmin`, then queried `/api/users` after the redaction rule no longer matched.

### 15. TaklTOme

- **Category:** Web
- **How I started:** I reviewed the app exploit surface and used the existing React2Shell-style exploit helper in the folder.
- **What failed first:** Looking for a fixed `/flag.txt` path was not enough because the flag filename was randomized.
- **Pivot:** Once command execution was available, the reliable move was to list root files and grep for the randomized flag filename.
- **Final method:** The exploit located `/.flag-d338ff60c6c3ec01530f3c0a267ea6f9.txt` and read it directly.

## Notes

- `PWN/OfftheRecord/flag.txt` and `PWN/Speedrun/flag.txt` contain local test placeholders as well as real writeup flags; the table uses the verified writeup flags.
- `Crypto/TwinPolaroids/flag.txt` was updated to match the solver/dist artifact.
- `ReverseEnginner/Deathnote/flag.txt` was updated after rerunning the local solver and binary verification.
- The open-tab `PrisonBreak/flag.txt` found under VS Code Trash duplicated the ZaWarudo flag and was not counted as a separate solved challenge.
