# STATUS — LMC Advanced CTF

Live solve tracker. Update the `Status` column as challenges land.

Legend: `✅ verified solved` · `🟡 probably solved (needs proof)` · `🟠 partial` ·
`⬜ not solved` · `🗑 decoy/stale`.

## PWN (you)

| Challenge | Status | Flag / note |
|---|---|---|
| Wrap Battle | ✅ verified solved | `LMC{content_length_lied_to_the_relay}` — CL+chunked BSS overflow; `/status` leaks XOR secret; `/snapshot` leaks PIE+libc (Debian 12, 2.36-9+deb12u14); `/correct` arbitrary write → FSOP (`_IO_list_all` → `_IO_wfile_jumps` → `system`). Flag byte-verified via `od -c` on instance. `pwn/1/` |
| cast_away | ✅ verified solved | `LMC{cast_to_the_wrong_type_at_the_desk}` — export-hash key via PROBE Hamming oracle; DOC-array path forgery → redacted RUN unlocks notes; FILE-struct libc leak; safe-linked tcache poison → fake Export object → `setcontext` → `system("/bin/sh")` → `cat /run/challenge/flag`. Remote rerun twice (fresh ASLR/secrets). `pwn/2/` |
| pier_pressure (The pier passed inspection) | ✅ verified solved | `LMC{inspection_notes_overflowed_the_pier}` — `PREVIEW 72` over-reads the 40-byte terminal buffer → canary + saved rbp + saved RIP (`main+0x16a1`) → PIE base; `FILE` (≤200) overflows the same buffer; `pop rdi;pop rsi;pop rdx;ret` @ `0x12f3` + `write@plt` leaks `write@got` → libc base (Debian 12, 2.36-9+deb12u14); return to `terminal()` and `system("/bin/sh")` → `cat /run/challenge/flag`. Remote rerun twice (fresh ASLR/canary). `pwn/4/` |
| spillway (Spillway to Heaven) | ✅ verified solved | `LMC{the_spillway_opened_to_heaven}` — `SNAPSHOT 64` over-reads a 32-byte stack buffer → canary + PIE leak; `EMERGENCY` 48-byte hex `memcpy` into 0x20 buffer → saved rbp/RIP smash; `leave;ret` pivot into `UPLOAD` shipment `.bss`; frames jump to `0x131b` (raw-syscall body past the random-key gate) and chain `close(3..14)` + `open`/`read`/`write` ORW under seccomp (remote fd 3 is a blocking socat fd). Remote rerun 3× (fresh ASLR/canary). `pwn/3/` |
| last_flush (The nightly cleanup) | ✅ verified solved | `LMC{the_nightly_cleanup_flushed_too_late}` — `SEAL` 64-bit gate via binary search (= secret2) + `PROBE` Hamming oracle recovers secret1 (XOR key = startup-UAF libc ptr `main_arena+0x60` ^ s1 ^ s2); `REVIEW` ignores `dropped` → UAF libc/heap leaks; `COMPACT` off-by-null on next chunk's **size** (len = chunk−8) → House of Einherjar (`0x260` B + `0x1000` C) → merged `0x1260` unsorted chunk overlapping B; carve Z → `DROP B` frees Z's chunk into tcache → safe-linked poison → `OPEN_SUMMARY`'s `fopen` FILE overwritten with `_fileno` = flag descriptor, `_flags=0xfbad0000`, `_IO_file_jumps` vtable, pre-set `_IO_buf_base` (skips malloc), tail shaped as the following chunk header; `REVIEW_SUMMARY` `fread`s + XORs. Remote wrapper leaves fds 3/4 open → journal=5, **flag=6**, summary=7 (fd 4 blocks). Remote rerun 3× (fresh ASLR/secrets/heap). `pwn/5/` |

## OSINT (you)

| Challenge | Status | Flag / note |
|---|---|---|
| — | — | — |

## Web

| Challenge | Status | Flag / note |
|---|---|---|
| — | — | — |

## Crypto

| Challenge | Status | Flag / note |
|---|---|---|
| Silt Beneath The Seal (Silt Happens) | 🟡 token recovered (crypto verified; remote SUBMIT pending) | `SILT-e6de17a311c45f1bd1d924d9356e2947` — LWE n=1 CVP recovers `hidden_offset=377516666749`; `hidden_parameter = anchor+offset`; 58-stone modular subset-sum via 2^27/2^31 MITM → mask `44c188b999781c01`; AES-256-GCM capsule tag verifies → submit token. Two fresh runs identical. `crypto/3/` |

## Forensics

| Challenge | Status | Flag / note |
|---|---|---|
| Broken Screen | ✅ verified solved | `LMC{xwd_r00t_w1nd0w}` — ttyd web shell (`player`) → `sudo -u xsrv /usr/bin/find` GTFOBins pivot → `xwd -root` on `DISPLAY=:1` (Xvfb root background pixmap `_XSETROOT_ID` 0x200007) → screenshot shows flag. `/home/xsrv/flag.txt` is a decoy (`LMC{nice_try_this_is_not_the_flag}}`). Verified: two capture methods pixel-identical + fresh rerun md5 `1940f43e801f825ec58fe74571a8a984`. `forensics/2/` |
| moon_memdump1 | ✅ verified solved | `LMC{GechIsn0tFailinLove@@@}` — Windows memdump; KeePass 2.51.1 open on `Hc3gSiv2.kdbx` ("Secret"); master password recovered via CVE-2023-32784 bullet-glyph leak (`•` runs → positions 2..N) + first-char brute-force against the KDBX AES-KDF `StreamStartBytes`. `teamwork/moon_memdump1/` |

## Reverse

| Challenge | Status | Flag / note |
|---|---|---|
| Siltware | 🟠 partial | JNI/FNV calibration cassette recovered; native certificate is `FLAG{tide_paddy_monsoon_7175700d}`, but the designated desk denied it and no remote `LMC{...}` was received. `reverse/Siltware/` |

## Misc

| Challenge | Status | Flag / note |
|---|---|---|
| — | — | — |

## AD

| Challenge | Status | Flag / note |
|---|---|---|
| — | — | — |

---

## Preflight (day of)

- [ ] Flag format confirmed `LMC{...}`
- [ ] Challenge list / categories pulled from platform
- [ ] Remote targets noted per challenge (CTFd sessions expire — capture output immediately)
- [ ] `pwn/` and `osint/` toolchains verified (see their READMEs)
