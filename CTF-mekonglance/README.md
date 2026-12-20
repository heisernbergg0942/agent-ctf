# LMC Advanced CTF — Mekong Lance

Competition workspace for **LMC Advanced CTF** (Mekong Lance).

## Essentials

| Item | Value |
|---|---|
| Competition | LMC Advanced CTF (Mekong Lance) |
| Flag format | `LMC{...}` |
| Event date | tomorrow — preflight in `STATUS.md` |
| Previously solved | `last-maintenance-window` → `LMC{fd284681e769238280b50c03a050b791de22e8aa}` |

## Categories & owners

| Category | Folder | Owner | Notes |
|---|---|---|---|
| PWN | `pwn/` | **you** | playbook + `_templates/` ready |
| OSINT | `osint/` | **you** | playbook + `_templates/` ready |
| Web | `web/` | — | |
| Crypto | `crypto/` | — | |
| Forensics | `forensics/` | — | |
| Reverse | `reverse/` | — | |
| Misc | `misc/` | — | |
| Active Directory | `ad/` | — | AD / domain attacks |
| Writeups | `WriteUP/` | — | combined submission writeups |

## Conventions

- One subfolder per challenge inside its category folder, artifacts + solver + writeup
  together (e.g. `pwn/<challenge>/solve.py`).
- **Flag output**: print `[+] FLAG: LMC{...}` — print it, don't just write it to a file.
- **Scripts**: `solve.py` for recovery/analysis, `exploit.py` for active exploit chains.
  Binary-based challenges take the binary path as an argument:
  `python3 solve.py ./binary`.
- **Do not overwrite original evidence/binaries.** Derived files go in `extracted/`,
  `strings.txt`, etc. (`extracted/` is already gitignored at the repo root).
- **Status labels** (used in `STATUS.md`): `verified solved`, `probably solved but needs
  proof`, `partial`, `not solved`, `decoy/stale artifact`.
- Writeup template lives in each owned category's `_templates/`. Combined writeups go in
  `WriteUP/`.

## Start here

0. **Load `ctf-fairplay-rules`** — mandatory fair-play & scope rules. 🚫 **Never scan
   ports** (connect only to the exact host:port in the brief — scanning can get you
   banned). If you can't solve it, stop and think — don't scan.
1. **Load `mekonglance-pwn`** — the tomorrow-scoped PWN-only session skill (your lane is
   PWN; ignore other categories).
2. Copy the right template into each challenge folder as it drops:
   `cp pwn/_templates/exploit.py pwn/<challenge>/`
3. Track progress in `STATUS.md` as you go.
4. Print `[+] FLAG: LMC{...}` when a solve lands.
