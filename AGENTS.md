# CNCC-2026 Workspace — Agent Instructions

## Project Overview

This is a **CTF (Capture The Flag) solving workspace**, not a buildable software
project. There are **no root package/test/lint manifests** (no `pyproject.toml`,
`package.json`, `Cargo.toml`, etc.). The repository collects challenges, solver
scripts, and writeups from several competitions:

| Directory | Competition / Purpose | Flag format |
|---|---|---|
| `FirstRound/` | CNCC 2026 first round (Crypto, Forensice, PWN, Team_Work, Web, WriteUP) | `MPTC{...}` |
| `FinalRound/` | CNCC 2026 final round (Crypto, Forensice, OSINT, PWN, ReverseEnginner, Team_Work, Web, WriteUP) | `MPTC{...}` |
| `HTB_CTF/` | HackTheBox Cyber Apocalypse CTF 2026: The Salt Crown (standalone, embedded repo kept out of Git via `.gitignore`) | `HTB{...}` |
| `MetaCTF/` | MetaCTF challenges, one folder per challenge | `MetaCTF{...}` |
| `PicoCTF/` | PicoCTF challenges | `picoCTF{...}` |
| `Test/` | Practice/off-competition challenges (e.g. `Test/PWN/librarian`) | varies |
| `CTF_Training/` | Training material (`CTF_Training/VPN/*.ovpn`, `CTF_Training/Web/ForgeNinja/`) | — |
| `tmp/` | Scratch space (`tmp/pdfs/`) | — |
| `Web/` | Empty | — |
| `CTF-Dashboard/` | Local web UI for workspace management (challenge browser, solver runner, flag/status tracker, web terminal). Run `python3 CTF-Dashboard/app.py` → http://127.0.0.1:7331. See `CTF-Dashboard/README.md`. | — |

The primary mode of operation is **autonomous challenge solving**: receive a
challenge, identify its category, analyze/exploit it, print the flag, and write
a `writeup.md`.

## Repository Structure and Conventions

- Each challenge lives in its own subdirectory under its category folder, with
  its artifacts (binaries, pcaps, images) alongside its solver and writeup.
- **Preserve misspelled category names** — these are real state, do not "fix" them:
  - `Forensice/` (not `Forensics/`)
  - `ReverseEnginner/` (not `ReverseEngineering/`)
- **FirstRound reverse challenges** are double-nested:
  `FirstRound/Forensice/Chall/ReverseEnginner/<challenge>/`. There is no
  top-level `ReverseEnginner/` in FirstRound.
- **Web challenges** are nested as `*/Web/Chall/<challenge>/` in FirstRound and
  FinalRound.
- `FirstRound/Team_Work/` and `FinalRound/Team_Work/` hold multi-category team
  challenges. `FinalRound/OSINT/` exists but is currently empty.
- `HTB_CTF/` has its own `.git` history and README with a full challenge
  inventory; it is excluded from the outer repo by `.gitignore`.
- `FinalRound/` category directories are mostly sparse — the populated content
  is `FinalRound/WriteUP/` (combined MPTC writeups + evidence) and
  `FinalRound/ReverseEnginner/EdgeCase/`. `FinalRound/` also has a stray
  `.agent.md` and `.tools/shot.sh`, but **no** `AGENTS.md`, `.opencode/`, or
  `.claude/` of its own — those were removed; the repo-root files govern.

## Solving Conventions

- **Script naming:** `solve.py` for general recovery scripts;
  `Exploit.py`/`exploit.py` for active exploit chains. Scripts live **inside
  the challenge directory** with their artifacts.
- Binary-based challenges: pass the binary path as an argument, e.g.
  `python3 solve.py ./binary`.
- **Flag output format:** print `[+] FLAG: MPTC{...}` (or the relevant format) —
  print it, don't just write it to a file.
- Do NOT overwrite original evidence/binaries. Put derived files in
  `extracted/`, `strings.txt`, etc. (`extracted/` is gitignored).
- For remote solves: capture request/response or exploit output **immediately** —
  CTFd sessions expire. Remote exploits may depend on session state
  (`CTFD_AUTHORIZATION` env var) that is not checked into the repo.
- Some `flag.txt` files in challenge dirs are local Docker test data and may
  differ from the real remote flag. Consult
  `FirstRound/WriteUP/verification_status_2026-06-28.md` before trusting one.
- Label challenge status honestly: `verified solved`,
  `probably solved but needs proof`, `partial`, `not solved`, or
  `decoy/stale artifact`.

## Build, Test, and Verification

There is no build system. "Testing" means syntax-checking and re-running solvers.
Python dependencies are pinned in `requirements.txt`; the full baseline check is
`./verify.sh` (syntax-checks every solver and re-runs the known-good ones below).
`CHALLENGES.md` indexes all solved challenges with a writeup.

```bash
# Syntax check a solver
python3 -m py_compile <solver.py>

# Known working reruns (from the repo root)
python3 FirstRound/Crypto/AquaraPhotoBomb/solve.py
python3 FirstRound/Crypto/CurveCollapse/solve.py
python3 FirstRound/PWN/SenpaiNoticeMe/solve.py FirstRound/PWN/SenpaiNoticeMe/senpai
python3 FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/solve.py \
  FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/death_note
```

A solver counts as *verified* only when a fresh rerun prints the flag or the
binary verification passes — a plain `flag.txt` alone is not proof.

## Writeups

Add or update `writeup.md` in the challenge directory after solving.
Standard format: **Category**, **Summary**, **Steps**, **Reproduce**, **Flag**:

```markdown
# Challenge Name

## Category
Web

## Summary
[One paragraph on the vulnerability and exploit chain]

## Steps
1. ...
2. ...

## Reproduce
```bash
python3 FirstRound/.../solve.py --target https://...
```

## Flag
MPTC{...}
```

Combined writeups live in `FirstRound/WriteUP/` and `FinalRound/WriteUP/`.
HTB_CTF tracks per-challenge status in `HTB_CTF/README.md`.

## Agent Tooling

- **OpenCode** config is repo-local at the root: `.opencode/opencode.json`
  (default agent `deepseek-ctf`, model `deepseek/deepseek-v4-pro`). The
  agent-to-skill routing table is in `.opencode/AGENT_ROSTER.md`.
- **MCP servers** (configured in that file):
  - **hexstrike-ai** at `http://127.0.0.1:8888` — dozens of security tools
    (nmap, sqlmap, ffuf, checksec, ghidra, volatility, hashcat, ...). Start with
    `python3 /home/kali/AI/hexstrike-ai/hexstrike_server.py --port 8888`.
    Prefer MCP tools over raw Bash when available.
  - **GhidraMCP** (port 8080) — Ghidra reverse-engineering bridge; requires
    Ghidra running with the plugin.
- **Category subagents** in `.opencode/agents/`: `crypto-solver`, `pwn-solver`,
  `web-solver`, `reverse-solver`, `forensics-solver`, `osint-solver`, `general`,
  plus pentest agents (web/api/cloud/mobile/network/windows).
- **Skills:** `ljagiello/ctf-skills` (`ctf-pwn`, `ctf-web`, `ctf-crypto`,
  `ctf-forensics`, `ctf-reverse`, `ctf-osint`, `ctf-misc`, `ctf-writeup`,
  `solve-challenge`, ...) are installed under user scope
  (`/home/kali/.agents/skills/`) and mirrored in repo-local `.agents/skills/`
  and `.claude/skills/`. The root `skills-lock.json` pins their hashes.
  CNCC-specific workflow skills are in `.opencode/skills/` — load
  `cncc-challenge-workflow` at the start of any CNCC solve, and
  `cncc-final-round-router` for FinalRound work.
- **CTF-Dashboard** (`CTF-Dashboard/app.py`, Flask, port 7331): local web UI to
  browse challenges, run solvers with live output, track flags/status (stored in
  gitignored `.ctf-tracker.json`), and open a web terminal in a challenge dir.
- Typical local tooling (Kali): pwntools (`pwn template`), `checksec`,
  `ROPgadget`, pycryptodome, SageMath, hashcat/john, sqlmap, ffuf, binwalk,
  volatility, tshark, exiftool.

## Security and Hygiene

- Never commit secrets: `token`, `.env*`, `SECRETS_local_only.txt`,
  `.claude/settings.local.json`, and `rockyou.txt` are gitignored — keep it
  that way.
- Large forensic containers (`*.ad1`, `*.mem`, evidence zips listed in
  `.gitignore`) are kept locally, not in Git.
- All exploitation here targets CTF infrastructure or local challenge
  artifacts. Do not point these tools at out-of-scope systems.
- Do not run `git commit`/`push` or other git mutations unless explicitly asked.
- Paths in existing writeups under `FirstRound/` are often **relative to
  `FirstRound/`** — prefix accordingly when running from the repo root.
