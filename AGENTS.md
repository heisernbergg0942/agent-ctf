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

## Competition Rules & Fair Play (MANDATORY — always follow)

These rules are binding for every session. **Never break them.**

**Fair Play**
- Collaborate only with members of your own team.
- Never share flags, solutions, hints, or write-ups with other teams during the
  competition, and never coordinate with other teams in any way.

**Prohibited Actions (strictly disqualifying)**
- Attacking any machine or IP address **other than the designated challenge
  targets**.
- Attacking, disrupting, or overloading the CTF platform, servers, or other
  participants' systems — including denial-of-service (DoS) attacks.
- Modifying or tampering with the scoreboard or scoring engine.
- Preventing other teams from flagging or solving challenges intentionally.
- Any other deliberate misconduct that harms the platform, infrastructure, or
  other teams.

**AI Tools & External Help**
- AI tools may help solve challenges but must **not** be used to attack anything
  outside the designated challenge machines, or to overload/disrupt the CTF
  infrastructure. All prohibited actions above also apply to AI-assisted work.

**Other**
- If a challenge seems unsolvable due to an unintended technical glitch, report
  it to organizers (they will never provide hints/answers).
- Do not photograph or record other teams' screens.
- Follow all event security measures.

**Scope enforcement:** every recon, exploit, and MCP tool call (hexstrike,
Ghidra, x64dbg, etc.) targets **only** challenge-provided targets and local
artifacts. If a command would hit an out-of-scope host, stop and reconsider.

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
- **MCP servers** (configured in that file; re-read at client start, so restart
  the session after changing them). Full setup notes: `docs/mcp-setup.md`.
  - **hexstrike-ai** at `http://127.0.0.1:8888` — 150 tools (nmap, sqlmap, ffuf,
    nuclei, checksec, pwntools/ROP, volatility, hashcat, ...). Start/stop with
    `bash /home/tong/AI/hexstrike-ai/hexstrike.sh {start|stop|status}`; the venv
    is `/home/tong/AI/hexstrike-ai/venv`. Prefer MCP tools over raw Bash.
  - **GhidraMCP 2.0** via `~/.local/bin/ghidra-mcp-wrapper` (28–30 tools:
    decompile, list_functions, rename, xrefs). Two modes:
    `gmcp-target <binary>` sets a headless PyGhidra target (autonomous, cached in
    `~/ghidra-projects`, best for solving); with no target it bridges to a Ghidra
    GUI running the GhidraMCP extension on `:8080`. `gmcp <binary>` runs it
    one-off; `gmcp-target --clear` reverts to GUI mode.
  - **ctf-neo4j** — 5 graph tools; connects, but every call errors until the
    ctf-platform REST facade at `:8001` exists (not in this repo).
  - **x64dbg** — 80 Windows-debugger tools (`GetDebugState`, `LoadBinary`,
    `SetBreakpoint`, `ReadMemory`, `Disassemble`, `DetectOEP`, `DumpModule`, …).
    Runs on the Windows host (x64dbg snapshot + `duty1g/x64dbg-mcp-server` plugin,
    `0.0.0.0:9094`); WSL reaches it at the NAT gateway
    `http://172.20.176.1:9094/`. Token in `~/.config/x64dbg-mcp/token` (referenced
    via `{file:…}`, never committed). After a Windows reboot run
    `x64dbg-start`; `x64dbg-start status` reports gateway/port/config drift.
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
