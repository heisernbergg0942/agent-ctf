---
name: solved-challenges-memory
description: Persistent memory of every challenge already solved in /home/kali/Documents/CNCC-2026 (CNCC FirstRound + FinalRound, plus HTB_CTF / PicoCTF / MetaCTF / Exam_Web_RTA cross-training). Use at the start of any CNCC session — especially FinalRound — to recall which flags/challenges are already solved, which are partial, and which techniques already worked. Load this before re-attempting or writing up any challenge.
---

# Solved Challenges Memory

Workspace: `/home/kali/Documents/CNCC-2026`
Last updated: 2026-08-14

This is the running ledger of solved challenges. **Flag formats:** `MPTC{...}` (CNCC),
`picoCTF{...}`, `HTB{...}`, `MetaCTF{...}`, `flag{...}`, `CTF{...}`.

Status legend:
- **verified** — local solver reruns and prints the flag.
- **remote** — flag captured from a live service; may not rerun without the live instance/session.
- **artifact** — flag present in `flag.txt`/writeup, solver not rerun this pass.

---

## PERSISTENT METHODOLOGY — "RECONFIRM" (apply to Crypto / PWN / Reverse)

Creator hint `RECONFIRM` = a reasoning strategy (unless it's a literal command/string/function/protocol field). Recheck every important assumption with independent evidence. Reproduce results instead of trusting notes/intuition.

**Focus: values parsed/transformed/validated/signed/verified/compared MORE THAN ONCE.** Ask whether the 1st and 2nd checks can disagree due to: encoding/decoding, integer conversion, signedness, truncation, normalization, state changes, timing, or different data representations.

Order of operations:
1. Reread title, description, hints, filenames, metadata, connection details.
2. Identify exact category + intended attack surface.
3. Inspect all files: hashes, type, arch, protections, imports, exports, symbols, strings, embedded resources.
4. Grep for `reconfirm`, `confirm`, `verify`, `validate`, `check`, `yes`, `admin`, `debug`, `flag`, `win`, and challenge-specific words.
5. Run the challenge normally; learn expected I/O.
6. Test simple/obvious inputs before complex payloads.
7. Test empty/malformed/repeated/negative/zero/min/max/boundary/case/encoded/decoded/signed/unsigned inputs.
8. Check hardcoded secrets, default creds, hidden commands, debug paths, unused funcs, reachable win/flag.
9. Compare textual vs binary representation of the same value.
10. Trace every validation step; note if data/state changes between checks.
11. Independently verify every crash/leak/oracle/bypass/crypto observation.
12. Maintain table: facts | assumptions | evidence | failed tests | open questions.
13. Separate confirmed facts from hypotheses; never present an untested guess as a finding.
14. Only after trivial paths fail, escalate: memory corruption, integer bugs, parser differentials, state confusion, races, weak crypto, nonce reuse, signature-verification flaws, hidden RE logic.
15. After each discovery, return to the hint and ask "What exactly have I not reconfirmed?"

Record exact commands/payloads/offsets/addresses/outputs/env differences + why each hypothesis succeeded/failed. Don't repeat failed work unless new evidence justifies it.

Core principle: **verify the obvious first, then escalate methodically.** The intended solution may be something already observed but not carefully reconfirmed.

---

## CNCC 2026 — FirstRound (the actual competition)

### Crypto
| # | Challenge | Flag | Status |
|---|---|---|---|
| 1 | Apsara PhotoBomb (`Crypto/AquaraPhotoBomb`) | `MPTC{n0nc3_r3u53_xor_b0th_ph0t0s_4nd_5ee_th3_4p54r4}` | verified (CTR keystream reuse → XOR frames) |
| 2 | Curve Collapse (`Crypto/CurveCollapse`) | `MPTC{my_fri3nd_15_n0t_4_g3n1u5}` | verified (genus-2 → elliptic quotient DLP + CRT) |
| 3 | DESRemix (`Crypto/DESRemix`) | `MPTC{0t_m34n_s3cur3_p9_s3t_ultr4_s3cur3_:))))}` | artifact |
| 4 | Twin Polaroids (`Crypto/TwinPolaroids`) | `MPTC{c0pp3rSm1th_m33ts_h4St4d_4t_4ngk0r_W4t}` | verified (Coppersmith prime-half + Hastad CRT) |
| 5 | RainbowBox (`Crypto/RainbowBox`) | `MetaCTF{fly-bitpl4ne}` | solved (RGB bitplane stego) |

### PWN
| # | Challenge | Flag | Status |
|---|---|---|---|
| 6 | Off the Record (`PWN/OfftheRecord`) | `MPTC{th3_1nt3rn_15_n0t_g3tt1ng_4_r41s3}` | remote (format-string `%9$s` reads .bss flag) |
| 7 | PressF (`PWN/PressF`) | `MPTC{n0th1ng_3v3r_g03s_wr0ng_unt1l_1t_d035_F}` | remote (ARX-hash command permutation) |
| 8 | Senpai Notice Me (`PWN/SenpaiNoticeMe`) | `MPTC{n0t1c3d_m3_f1n4lly!!}` | verified (invert 5-round verifier) |
| 9 | SpeedRun (`PWN/Speedrun`) | `MPTC{sw34ty_p4lms_fr4m3_p3rf3ct_n3w_pb}` | remote (partial RIP overwrite → win()) |
| 10 | Claw (`PWN/Claw`) | `MPTC{th3_cl4w_w4s_r1gg3d_4ll_4l0ng_gg}` | remote |

### Reverse Engineering (`Forensice/Chall/ReverseEnginner/`)
| # | Challenge | Flag | Status |
|---|---|---|---|
| 11 | Death Note | `MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}` | verified |
| 12 | Never Gonna | `MPTC{n3v3r_g0nn4_g1v3_y0u_up}` | verified |
| 13 | Stonks | `MPTC{d1am0nd_h4nds_2_th3_m00n}` | verified (invert Feistel) |
| 14 | ZaWarudo | `MPTC{n0t_3v3n_za_warudo_st0pp3d_u}` | artifact (WASM dropper; decoys: `MPTC{toki_yo_tomare_k0n0_d10_da}`, `MPTC{d10_br4nd0_w0rld_0v3r_h34v3n}`) |

### Forensics
| # | Challenge | Flag | Status |
|---|---|---|---|
| 15 | ClickFix (`Forensice/Chall/ClickFix`) | `MPTC{s0van_p4ss3d_hum4n_v3r1fy_but_g0t_p0w3rsh3ll_3x3cut3d_job_zin}` | solved (AD1 image + LNK) |
| 16 | SivGech (`Forensice/Chall/SivGech`) | `MPTC{p455w0rd_nh0m_d4k_j3ng_s3cur3_kl4ng_0rt_b0ng_b0ng}` | solved (SAM/SYSTEM hash + Telegram pw) |
| 17 | Cake (`Test/CNCC-Test/Team_Work`) | `MPTC{m4cr0_l4y3r_c4k3_1ns1d3_w0rd_d0cum3nt}` | solved (Office VBA macro) |

### Web
| # | Challenge | Flag | Status |
|---|---|---|---|
| 18 | NOSQL-INjection (`Web/Chall/NOSQL-INjection`) | `MPTC{mforst3r1ng_n0sql_1nj3ct10n_in_2026_97745cd52}` | remote (NoSQL op inject + mass assignment) |
| 19 | Talk to me babe (`Web/Chall/TaklTOme`) | `MPTC{N0_talk_to_me_you_read_my_m1nd_77b794d259}` | remote (React2Shell RCE) |
| 20 | Overclock (`Web/Chall/Overclock`) | `MPTC{Y_que_fue_no_hiciste_na}` | remote (YAML deser + GraphQL) |
| 21 | Angry Employee (`Web/Chall/AngryEmployee`) | `MPTC{y0u_d3s3rve_1t_4_firing_m3}` | remote (BOLA/IDOR) |
| 22 | ICMP Industries (`Web/Chall/ICMPIndustries`) | `flag:sneaky_submission` | solved (IDOR profile enum) |
| 23 | Can see, Can't have (`Test/CNCC-Test/`) | `MPTC{1_c@n_g3t_4nyth1ng_w1th_SST1}` | solved (Go template SSTI `{{.File}}`) |

### Team Work
| # | Challenge | Flag | Status |
|---|---|---|---|
| 24 | Ghost Command Level 2 (`Team_Work/Ghost_Command_level2`) | `MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}` | verified |
| 25 | TakeumFinancialTicket (`Team_Work/TakeumFinancialTicket`) | `MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}` | verified |

### OSINT
| # | Challenge | Flag | Status |
|---|---|---|---|
| 26 | Information in Plain Sight | (OSINT, 250 pts) | platform solve; no local artifact |

### Platform-only solves (no local folder)
`Boss` (Web 250) — solved on platform, no local artifact.

---

## CNCC 2026 — FinalRound

| # | Challenge | Flag | Status |
|---|---|---|---|
| 1 | BEAM phishing → RCE (`Web/Chall/BEAM-phishing-rce`) | `MPTC{c3o_st1ll_f3ll_f0r_ph1shing}` | remote (creds `admin:BeamShare2026!`) |
| 2 | YamalBio (`Web/Chall/YamalBio`) | `CTF{y4ml_d3s3r1aliz4ti0n_m33ts_gr4phql_bfla}` | remote (JWT HS256 forge + YAML deser) |
| 3 | OVERCLOCK (`Web/Chall/OVERCLOCK`) | `MPTC{modern_cyber_cafe_modern_problem}` | remote (mass-assignment → LLM tool abuse → SQLite `VACUUM INTO` webshell → root) |
| 4 | KylianDictator (`Web/Chall/KylianDictator`) | `MPTC{kylian_el_dictador}` | solved (Tera SSTI → PocketBase superuser → `/api/sql` + `readfile("flag.txt")`) |

**FinalRound folders still empty (waiting):** `Crypto/`, `Forensice/`, `OSINT/`, `PWN/`, `ReverseEnginner/`, `Team_Work/`.

---

## Cross-training — HTB_CTF

### Crypto
AncientArtifacts `HTB{zl1b_func710n5_r34lly_5houldn7_b3_us3d_1n_cryp70!}` · The Ashen Field `HTB{e1th3r_gr0bn3r_0r_v4r13ty___1t_st1ll_w0rks!th4nks_f4l4y_f0r_y0ur_4tt4ck_0n_HFE}` · False Witness · Fractured Seal

### PWN
Heavy is the Krown `HTB{h34vy_15_th3_kr0wn_7h4t_w34r5_th3_w31gh7_0f_4uth0r17y}` · RINg the Bell `HTB{R1ng4_R1ng4_R1111111nG_789e1d429126479294131b23f0ac6ed8}` · The Corroded Crown `HTB{th3_cr0wn_h45_b33n_p01s0n3d_cc4ecdfa75335fc593e9fa5394829b64}` · The Emptiness Machine `HTB{f4ll1ng_4_th3_pr0m1s3_0f_th3_3mptin355_m4ch1ne :)_d773e6aa1ece9926772489f41d2ff765}` · The Hinge Whisper `HTB{th3_h1ng3_wh1sp3r5_t0_th0s3_wh0_l1st3n_169d68a1a3c6d1a69ffc52b062784ed5}` · Words from the Past `HTB{f1v3_byt3s_0f_pr3c1s10n_t0 rul3_th3m_4ll_dcca0e0370f0b546274accf2570381a0}`

### Reverse
Cinderbound `MPTC{c1nd3rbound_v0w5}` · Cinder Engine `HTB{c1nd3r_3ng1n3_unw0und}` · Secondhand `HTB{WHY_S00_345Y_H0N}` · First Mark `MPTC{cut_f0r_th3_P1NT}` · Reverse/2 `HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}` · Reverse/5 `HTB{d473_71m3_4nd_64ckd00r5}`

### Forensics
Force Push `HTB{th3_r3l1qu4ry_n3v3r_f0rg3ts}` · Harvesting Severed Threads `HTB{h4rv3st1ng_s3v3r3d_thr34ds_w1th_k3rn3l_k3yr1ng_4nd_w1r3gu4rd_3xf1l_brrr_brrr_brrr!!}` · Remnant `HTB{ferry_crossing_dock_seal_828ec8fe7b0237437fe185e23802dead}` · Deception Strategy · The Ash-Binder Signature · The Compressed Truth

### Web
Archonyx `HTB{wh4t_th3_l3dg3r_cl34rs_th3_c04st_b3l13v3s_603d46011796da450a2e612126616d29}` · Gatery `HTB{w3lc0me_b3y0nd_th3_g4t3_49f096310447bb270412caa1d7051e02}` · Massagold `HTB{m3554g3_1n_7h3_cu570dy_ch41n_aeadd012cdced919a7ad9bb92156f318}` · Provisioneds `HTB{j00mla_g4dg3t_ch41n_4r3_fun_r1ght?_b51cbb149c24974f7ab499f6a0e4e849}` · Signetry · digital-buccaneer · handle-with-care · impossible-survey · interactive-protection · seriously-questionable

### Mobile / Misc / AI / Other
Overstrike `HTB{0v3rstr1k3_r3cut_th3_w0rld_s34l_by_f0rg1ng_th3_mark}` · Proofmark `HTB{p3rf3ct_f4c3_tru3_sp1n3}` · SaltCrown `HTB{p3rf3ct_f4c3_wr0ng_sp1n3}` · Ash-Vault Interlock `HTB{4sh_v4ult_1nt3rl0ck_s3aled_8daf480fcea3583ae2343e1965085bbb}` · Mement0 `HTB{sk1lls_st1ll_pr3ss_th3_m4rk}` · Hollow Courier `HTB{thr33_kn0ck5_0n_s34led_g4t3s_b0cb8941dcf8ac5c04612d16c97e7c2a}` · The Forged Signet `HTB{th3_f1rst_m4rk_1s_4_h1dd3n_x0r_p3r10d_51c66010d3901477468688d904708331}` · The Coin That Won't Land `HTB{epr_0ath_0p3ns_b0th_w4ys_04c81071b736c0ecc36516c35220fb99}` · The Counting House `HTB{f0rg3d_r34d_4nd_s3ttl3d_t0_th3_s1lv3r_9cfaac1748ba985a17bb7ab4236b9993}`

---

## Cross-training — PicoCTF
| Challenge | Flag |
|---|---|
| MSS_ADVANCE Revenge | `picoCTF{MSS_Advance_but_we_brought_it_back_and_made_it_harder!!!}` |
| ORDER ORDER (CrystalPeak) | `picoCTF{s3c0nd_0rd3r_1t_1s_4611c226}` |

## Cross-training — MetaCTF
BrandKit `MetaCTF{ju5t_a_b17_0f_f1l3_3x3cut10n_a5_a_tr3at}` · BugDrop `MetaCTF{bl1nd_xss_4dm1n_b0t_ftw}` · Hiding Deep Within `MetaCTF{Oh_b01_y0uv3_f0und_m33333}` · Impossible Login `MetaCTF{Local_Root_Login_Proof}` · Livestream `MetaCTF{W3b_S0cket_4ssignm3nt!}` · SillyHR `MetaCTF{ugh_why_all_of_my_file_upload_implementations_are_so_vulnerable}` · SuperQuickLogicInvitational `MetaCTF{wh4t_1s_7h3_fl4g_f0r_7hi5_ch5l1eng3}` · VulnerabilityThroughCustomizability `MetaCTF{if_you_see_this_the_devel0per_messed_up}` · PixelPerfect (partial) · satellite-command (partial) · Microdosing (partial)

### Custodian (Pwn, `MetaCTF/Custodian/`) — SOLVED
`SkillBit{custod14n_fmt5tr_l34k_pl4s_b0f_p4st_c4n4ry_r0p_t0_5h3ll}` — remote `kubenode.mctf.io:31101`

Chain: (1) login password `warden-stillwater-2026`; (2) create item named `%p.%p.%p.%p.%p.%p.%p`, then `audit` (6) calls `printf(last_op)` (missing `"%s"`) → **format-string leak**; the **3rd leaked `%p`** is a libc pointer at offset `0x1d1460` → `libc_base = leak - 0x1d1460`. (3) `transfer` (7) sets `in_transfer`, then `finalize` (8) reads up to 512 note bytes via raw `read()` into a ~136-byte stack buffer in `op_finalize` (no canary) → **overflow past saved return address at offset `0xb8`**. (4) ret2libc: `"A"*0xb8 + ret + pop_rdi_ret + "/bin/sh" + system`. Offsets in provided glibc 2.35: `system=0x50d70`, `/bin/sh=0x1d8678`, `pop rdi;ret=0x2a3e5`, `ret=0x29139` (single `ret` for stack alignment). `solve.py` + `writeup.md` present in challenge dir.

Note: "warden-sH3" is a `strings` false-positive (immediate `"warden-s"` + instruction bytes `48 33`), not a real username — login is password-only.

### Loose Ends (Forensics/PCAP, `MetaCTF/LooseEnds/`) — SOLVED
`SkillBit{a65100815115201cd380c11c1276d3bc}`

Chain: the pcap is 99% decoy noise (DNS/NTP/SSDP/mDNS/ICMP + TLS to random IPs). The real exfil is one local HTTP git-smart-protocol session `10.13.37.2:51810 → 10.13.37.1:8080` cloning `payflow-core.git` (`GET /info/refs?service=git-upload-pack` + `POST /git-upload-pack`). Reassemble the pack by parsing pkt-lines and concatenating `side-band-64k` code-`0x01` payloads, then `git index-pack` it. The flag is `SETTLEMENT_SIGNING_KEY` inside `deploy/.env.staging`, committed in "ci: wire up staging deploy env" (HEAD is "ci: stop tracking secrets, source from vault"). `solve.py` + `writeup.md` present.

### PassWasm (Reverse/WASM, `MetaCTF/PassWasm/`) — SOLVED
`MetaCTF{42863724579039578812}` (the diary password IS the flag)

Chain: Rust→WASM `validate_password` checks len==29 + wrapper `MetaCTF{...}`, then parses 20 digits into a 20-field struct and applies ~24 arithmetic constraints. `wasm-decompile` + z3 solve. **RECONFIRM trap:** decompiler reuses local names — at block `B_p` it pre-loads `f = d.j` (digit 9) and `g = d.r` (digit 17); reading them as `d.f`/`d.g` (digits 5/6) gives contradictory equations. Correct mapping → digits `42863724579039578812`. `solve.py` (z3) + `writeup.md` + `.wasm`/`.js` saved.

## Exam_Web_RTA (two-Flask-app kill chain) — SOLVED
JWT alg:none → SQLi → XXE → SSRF cred leak → OAuth scope escalation → OTP brute force.
Key answers: admin `notatypicalsysadmin` · leaked cred `user_4fb784910ed8:96f93a0125b41076d95202584538194c` · client_id `client_1337` · Bob CC `4367 9701 5608 8497` · OAuth client_secret `43823485`.

---

## Not solved / partial (still open)

| Challenge | State |
|---|---|
| `Crypto/MomSaidWeHaveAESAtHome` | partial — 4-byte key recovery Z3 timed out |
| `PWN/Trojanhouse` | partial/stale — binary not executable |
| `PWN/PRISON BREAK\n` | partial/stale — trailing-newline dir name, binary `664` |
| `Web/Chall/MCP` | partial — `Exploit.py` present, no flag |
| `Web/Chall/MyAssistant` / `My_assistaint` | empty |
| `Web/Chall/AngryEmployee` (folder) | empty (flag known from writeup) |
| `Forensice/Chall/Stregoth`, `file_flusp`, `tele_image` | empty |
| `Team_Work/AskUsOutTonight`, `Doctor`, `phets.as` | empty |


---

## Operating notes (from verification_status_2026-06-28.md)
- `PWN/OfftheRecord/flag.txt`, `PWN/Speedrun/flag.txt` are **local test placeholders**; use the writeup flags.
- `ReverseEnginner/Deathnote/solve.py` prints decoy `MPTC{d34th_n0t3_wr0ng_p4g3_uwu}`; the real flag is `MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}`.
- Remote flags (OfftheRecord, PressF, Speedrun, Claw, NOSQL-INjection, TaklTOme, Overclock, YamalBio, BEAM, OVERCLOCK) require the live service; capture output immediately.
- Path quirk: `Forensice/` (not Forensics), `ReverseEnginner/` (not ReverseEngineering); Reverse lives under `Forensice/Chall/ReverseEnginner/`.
