---
name: mekonglance-pwn
description: LMC Advanced CTF (Mekong Lance) PWN-only session workflow for tomorrow. Load when solving PWN binaries in CTF-mekonglance. Locks work to PWN only, enforces a hard NO PORT SCANNING rule (connect only to the exact host:port in the brief — scanning can get you banned), and walks the checksec→reverse→exploit→remote→writeup loop using CTF-mekonglance/pwn/_templates/.
---

# Mekong Lance — PWN Session (tomorrow)

You are solving **PWN only** for the LMC Advanced CTF. Everything below is binding.

## Hard constraints (non-negotiable)

1. **PWN only.** If a challenge is web, crypto, forensics, reverse, misc, AD, or OSINT,
   do **not** attempt to solve it yourself. Leave it for a teammate or hand it off. Your
   lane is PWN.
2. **🚫 NO PORT SCANNING — ever.** Do not run nmap, masscan, rustscan, `nc -z`, `-sV`,
   `-sC`, `-p-`, or any service enumeration against any challenge host. Connect **only**
   to the exact `host:port` named in the challenge brief (the single socket/nc endpoint).
   Do not probe other ports on that host. **Scanning can get the team banned.**
3. **If you cannot solve a challenge, STOP.** Do not fall back to scanning or fuzzing the
   service surface. Re-read the binary, check your offsets, ask a teammate, or report to
   organizers — never scan.
4. Load `ctf-fairplay-rules` first and run its Scope Gate before every action.

## Where things live

- Challenge dirs: `CTF-mekonglance/pwn/<challenge>/`
- Templates: `CTF-mekonglance/pwn/_templates/exploit.py` and `_templates/writeup.md`
- Tracker: `CTF-mekonglance/STATUS.md` (PWN table)
- Flag format: `LMC{...}` — print `[+] FLAG: LMC{...}`

## Workflow per binary (in order)

1. **Set up** the challenge dir and copy the template:
   ```bash
   mkdir -p CTF-mekonglance/pwn/<challenge>
   cp CTF-mekonglance/pwn/_templates/exploit.py CTF-mekonglance/pwn/<challenge>/
   ```
2. **Recon the binary (local, no network):**
   ```bash
   file ./chall
   checksec --file=./chall
   strings -a ./chall | grep -iE 'flag|LMC|win|sh'
   ./chall
   ```
3. **Reverse** it (Ghidra `gmcp-target ./chall` or objdump) to find the bug and the
   offset.
4. **Build the exploit locally** first:
   ```bash
   python3 exploit.py --local ./chall
   ```
   If a `libc.so.6` + `ld` are shipped, `pwninit` them and test against that exact libc.
5. **Go remote** — connect **only** to the given host:port, no scanning:
   ```bash
   python3 exploit.py --host <ip> --port <port>
   ```
   Capture the flag output immediately (CTFd sessions expire).
6. **Record** — write `writeup.md` from the template, update `STATUS.md`, print the flag.

## Gotchas (from prior solves in this repo)

- Local vs remote libc drift — `pwninit` the shipped libc; never trust offsets from a
  different libc.
- `main` never returns / `exit(0)` loop → the "write overwrites its own return address"
  or a stack pivot may be the real trigger.
- Decoy `win()`/`backdoor()` functions — verify the call actually yields the flag.
- Stack alignment: insert a bare `ret` before `system` (`movaps`).
- Remote instances expire fast — do the local solve offline, then hit remote once ready.
- **The service wrapper keeps extra descriptors open.** Verified on `pwn/5`
  (`last_flush`): fds 3 and 4 are blocking streams, so the program's own
  `journal/flag/summary` land on 5/6/7 — the flag was **fd 6**, not fd 4.
  Never hard-code fd 4 for `open("/run/challenge/flag")`; scan candidate
  descriptors, and remember a descriptor that blocks in `read()` wedges the
  process (use a short socket timeout and rotate the order on a fresh
  connection). `pwn/3` saw the same wrapper behaviour (`close(3..14)` before
  ORW).
- **A "crash" that takes exactly your socket timeout is a blocking `read()`, not
  a crash.** Check elapsed time before debugging the wrong thing.
- **glibc ≥ 2.31 tcache**: `tcache_get` is only reached while
  `tcache->counts[idx] > 0`, so a two-pop poison needs **two** entries in the
  bin (free a second same-size chunk before the poisoned one) or the second
  `malloc` silently returns an unrelated chunk.
- **Off-by-null at `chunk + len`**: with `len = chunk_size - 8` the NUL lands on
  the *next* chunk's **size** field (not `prev_size`). To get a House of
  Einherjar, make the next chunk a size-`0x?01` chunk (e.g. `0x1001`) so the
  null only clears `PREV_INUSE`, and write that chunk's `prev_size` in the last
  8 bytes of the overflowing record.
- **`fopen`'s `malloc(0x1d8)` FILE chunk** can be made deterministic: it comes
  from the unsorted `last_remainder` (split from the front) or from the top.
  Writing 600 bytes over a `0x1e0` chunk overflows 0x88 bytes — allocate a
  record right after it and craft that record's header inside the payload, or
  pre-set `_IO_buf_base` to skip `_IO_doallocbuf`'s extra `malloc`.
- **`main_arena` offset** without symbols: libc's `DT_RELR` table contains the
  `main_arena.next = &main_arena` self-relocation; find the entry at
  `off + 0x870` whose stored value equals `off`, then
  `unsorted_chunks = main_arena + 0x60`.


## Skill routing (only when needed)

`ctf-pwn` for technique depth · `craft-rop-chains-with-angrop` only to assemble a ROP
chain · `ctf-pwn-ret2win-leak` / `ctf-pwn-rop-orw-chain` for those archetypes.
