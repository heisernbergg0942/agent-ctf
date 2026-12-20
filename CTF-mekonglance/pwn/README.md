# PWN — Playbook

Quick workflow for each binary. Tooling assumes Kali (pwntools, gdb+pwndbg).

## Workflow (do in order)

1. **Identify** — `file`, `checksec`, `strings`, run it.
   ```bash
   file ./chall
   checksec --file=./chall
   strings -a ./chall | grep -iE 'flag|LMC|win|sh'
   ./chall
   ```
2. **Reverse** — Ghidra (`gmcp-target ./chall`) or objdump. Find the bug:
   overflow offset, format string, use-after-free, etc.
3. **Build exploit** — copy `_templates/exploit.py` in, set offsets/libc, run local:
   ```bash
   python3 exploit.py --local ./chall
   ```
4. **Remote** — swap host/port, capture flag output immediately:
   ```bash
   python3 exploit.py --host <ip> --port <port>
   ```
5. **Record** — write `writeup.md` from `_templates/writeup.md`, update `STATUS.md`,
   print `[+] FLAG: LMC{...}`.

## Tool reference

| Task | Tool |
|---|---|
| Protections | `checksec` |
| Gadgets | `ROPgadget --binary ./chall`, `ropper` |
| libc one-gadgets | `one_gadget libc.so.6` |
| Debug | `gdb -q ./chall` + pwndbg (`pwn template` if quick) |
| libc lookup | `libc.rip`, `pwninit` (pair binary + libc + ld) |
| Format-string | pwntools `fmtstr_payload` |
| Heap | `pwninit` + `glibc-all-in-one`, `libc-database` |

## Gotchas (from prior solves in this repo)

- **Local vs remote libc drift** — never trust offsets from a different libc than the
  one shipped. `pwninit` the exact `libc.so.6` + `ld` and test against *that*.
- **`main` never returns / `exit(0)` loop** — a "write overwrites its own return
  address" or pivot path may be the real trigger (see FLAG_YARD `3W`).
- **Decoy win/backdoor functions** — verify the call actually leads to the flag.
- **Stack alignment** — `system()` needs a 16-byte aligned `rsp` (`movaps`); insert a
  bare `ret` gadget before it.
- Capture remote exploit output immediately — CTFd sessions expire.

## Skill routing

Load `ctf-pwn` for technique depth; `craft-rop-chains-with-angrop` only when actually
assembling a ROP chain; `ctf-pwn-ret2win-leak` / `ctf-pwn-rop-orw-chain` for those
specific archetypes.
