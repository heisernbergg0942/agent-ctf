# Gate gate gate

## Category
Pwn (format string / custom-hash password gate)

## Status
**Partial / blocked — flag not recovered.** The challenge binary `chall` (packaged in
`chall.zip`, 1,073,375 bytes, md5 `fd95dd090e2a7ba0b985f2c767bee63f`) is only distributed
via a Google Drive link (`1VJAeNU7TfY_B4L1gkFiuOAggfwKZKomL`) that is under Google's
per-file `downloadQuotaExceeded` limit (both the web endpoint and the Drive v2/v3 API
return the quota page). The CNCC CTFd gateway (`challenges.cncc-2026.xyz`) is also down
(Cloudflare 530 / error 1033). No local copy, git object, Wayback snapshot, or public
mirror exists. Full live-service analysis is below; solution completes once `chall` is
obtained.

## Target
- `nc 34.87.191.188 9004` (socat-spawned `./chall` in a Docker container,
  `HOME=/home/ctfuser`, `HOSTNAME=7e3ba529bd08`).
- Flag is a file read only on successful password check.

## Service flow (captured live)
```
=== GATE 1 ===
What your name?
> <name>
<name>
Success
=== GATE 2 ===
Debug leak: 0x7f........da0
Success
=== GATE 3 ===
Password:
> <pw>   -> Wrong! Number of attempts: 3   (decrements 3,2,1,0)
...
        -> Inconnect            (after 4 wrong attempts, misspelling of "Incorrect")
```

## Recovered primitives (live)
Gate 1 reads raw bytes with `read(0, name, 63)` into a 64-byte stack buffer and then calls
`printf(name)` — a **format-string vulnerability**. Gate 2 leaks a libc pointer. Gate 3
reads a password with `read(0, pw, ~63)` and runs a custom hash (4 attempts).

From `printf(name)` the following variadic argument slots are recoverable:

| Slot | Value | Meaning |
|---|---|---|
| 1 | `&name_buffer` | stack buffer address (also `%1$s` = our input) |
| 3 | libc ptr (`libc+0x?8b2`) | libc code |
| 5 | ld.so ptr (`ld_base+0x8040`) | ld.so code (read-only) |
| 6–13 | our input | the 64-byte name buffer (8 slots) |
| 14,25,28 | `buffer+0x188` | pointer to argv[0] storage |
| 15,18,19 | stack canary | |
| 16 | `buffer+0x70` | address of main's saved RBP |
| 17 | `base+0x1ab4` | gate1 saved RIP (return into main) |
| 21 | libc code | |
| 30,43 | `base+0x3d68` | `.fini_array[0]` (RELRO, read-only) |
| 47 | `base+0x11b0` | `_start` |
| 55 | stack | argv[0] string pointer ("./chall") |
| 69 | ld.so base | page-aligned, `%s` gives `\x7fELF` |
| 79 | `base+0x40` | AT_PHDR ⇒ **PIE base = slot79 - 0x40** |
| 89 | `base+0x11b0` | AT_ENTRY (`_start`) |

`read` semantics: reads up to 63 bytes, no newline handling; NUL bytes are stored and
terminate the printf format string. Bytes after the first NUL stay in the buffer and are
referenceable as pointer data via `%N$s` / `%N$n`.

## Exact libc / loader (identified)
The CNCC Final Round PWN image ships its runtime; the same files are in
`FinalRound/PWN/*/dist/`:
- `libc.so.6` — **Ubuntu GLIBC 2.35-0ubuntu3.13**, size 2,220,400, md5
  `da28dbab52c3bf778ba65fe790fefd55`
  - `system` = 0x50d70, `__libc_start_main` = 0x29dc0, `printf` = 0x606f0,
    `puts` = 0x80e50, `read` = 0x114850, `write` = 0x1148f0,
    `_IO_2_1_stdout_` = 0x21b780, `_IO_file_jumps` = 0x217600,
    `_IO_2_1_stdin_` = 0x21aaa0, `__free_hook` = 0x2214a8.
- `ld-linux-x86-64.so.2` — same Ubuntu build, size 240,936, md5
  `64d660351318af4401f19e2fef7c74de`.
- Protection on the live binary: PIE, NX, canary, **full RELRO** (write to
  `base+0x3d68` faults — the page is read-only).

## Why the live path is capped (analysis)
1. **No reachable return-address storage.** The gate-1 saved RIP lives at `buffer+0x58`;
   main's saved RIP at `buffer+0x78`. Scanning every variadic argument slot (1–140) shows
   no slot whose *value* points at either; the reachable stack pointers are only
   `buffer+0` , `buffer+0x70` (main's saved RBP), and the argv/envp array entries
   (`+0x178…+0x198`, `+0x9xx`). So a one-shot `%n` cannot target a saved RIP.
2. **glibc positional-argument caching.** `%N$` specs are pre-fetched before output, so
   the classic self-modifying-argument chain (`%14$hn` to rewrite a later pointer slot,
   then `%55$n`) does **not** observe the write. (Verified: writing 100 to arg20 storage
   then `%20$p` still prints the old `0x1`.)
3. **Sequential specifiers are lazy** (verified: a sequential `%hn` at position 16
   followed by `%p` at position 20 *does* read the modified value), but reaching a useful
   high-index pointer (arg55) requires ≥55 conversions > the 63-byte format-string limit;
   the low-index reachable targets (`arg6`, `arg20`) hold only low-address/our-data values.
4. **Full RELRO** blocks `.fini_array`/`.got` overwrites. The only writable libc/ld
   pointer found (slot 31/44, in the ld.so BSS just past `ld_base+0x3ad28`) is not a live
   control-flow pointer (corrupting it does not alter exit).
5. The Gate-3 password is a content-dependent fixed secret (brute-forcing lengths 1–63
   and all obviOus/leaked-derived candidates fails), i.e. it must be recovered by
   reversing the custom hash in the binary.

Root cause of the failure: **external dependency** (challenge binary behind a globally
quota-exceeded Drive file) + the live-only primitives provably cannot reach the password
or a control-flow target.

## Next steps (once `chall` is available)
```bash
file chall; checksec --file=chall
strings -a chall | grep -iE 'Inconnect|attempts|hash|flag'
# disassemble the gate functions (main ≈ base+0x1a2d, gate1's return into main = base+0x1ab4)
objdump -d -M intel chall
# reverse the custom hash, compute the password, send it in Gate 3
python3 solve.py --host 34.87.191.188 --port 9004 --binary ./chall
```
The leak/gather tooling in `gather.py` reproduces the full slot map above.

## Reproduce (leaks / live analysis)
```bash
python3 FinalRound/PWN/GateGateGate/gather.py --host 34.87.191.188 --port 9004
```

## Live-only follow-up (2026-11-28) — independent re-verification

Re-ran the live service at `34.87.191.188:9004` to either break the five blockers or
confirm them. Results:

- **ASLR is genuinely fresh per connection.** Three consecutive connects gave
  buffer/libc/PIE `0x7ffd…/0x7f31…/0x5600…`, `0x7ffe…/0x7f09…/0x55d0…`,
  `0x7ffe…/0x7f8b…/0x55fb…`. A two-connection "leak then reuse offsets" attack is
  impossible (socat re-`exec`s the binary each accept).
- **No writable return-address slot (re-confirmed in single connections).** Leaking
  `slot1` (buffer) together with every stack-pointer slot gives buffer-relative offsets
  only `+0x70, +0x178, +0x180, +0x188, +0x198, +0x369, +0x379`, plus argv/envp string
  pointers at `+0x9xx…+0x21xx`. Nothing at `+0x50` (gate1 saved RBP), `+0x58` (gate1
  saved RIP) or `+0x78` (main saved RIP). PIE-pointer slots are only `0x1ab4, 0x1a2d,
  0x3d68 (RELRO/RO), 0x11b0, 0x11d5, 0x40`. So `%n` cannot hit a saved RIP or a
  writable PIE control structure.
- **Environment/argv leak ruled out.** `%s` of the high-stack pointer slots (55,57–66,
  101,105,107) yields only `./chall`, `PATH=…`, `HOSTNAME=7e3ba529bd08`,
  `HOME=/home/ctfuser`, `SOCAT_*` — no password/flag/env secret.
- **Gate 3 has no easy oracle.** The password is never `printf`'d (format specifiers are
  literal). EOF (`shutdown(SHUT_WR)`) silently exits. Newline, NUL, and 63-byte
  no-NUL inputs all just decrement attempts. Sending >63 bytes in one write splits
  across the 4 attempts (`read` count is 63), so there is **no overflow**. A curated
  themed dictionary (GateGateGate/gate/matrix/neo/redpill/MPTC/cncc2026/…, plus
  `pw == gate1 name`) all fail — the secret is genuinely content-dependent and not a
  common word.
- The only writable non-stack pointer (slot 31/44, ld.so-adjacent anon/heap) was again
  found not to be a live control-flow pointer; and a format-string write can never
  synthesise an address it does not already hold (write count ≤ `INT_MAX`, so it cannot
  form a `0x55…`/`0x7f…` pointer).

**Verdict (unchanged): not solvable from the live service alone.** The single biggest
blocker is that **the format-string write primitive reaches only stack/heap slots that
are not control-flow targets (no `%n` slot points at a saved RIP, and no writable
PIE/libc control structure is addressable), while the Gate-3 password is a true
custom-hash secret with no live oracle.** Recovering it requires reversing `chall`,
which is only distributed via the globally quota-exceeded Google Drive file (the 1103-byte
`chall.zip` fetch is a Drive 403/error stub, not the 1,073,375-byte real archive).

## Flag
Not recovered (blocked: `chall.zip` unavailable — Google Drive global download quota;
CTFd gateway down; live-only primitives provably cannot reach a control target or the
password).
