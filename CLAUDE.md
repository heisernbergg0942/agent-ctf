# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A **CTF solving workspace**, not a buildable software project. There is no root
package manifest, no test framework, no lint config. It collects challenges,
solver scripts, and writeups across many competitions, plus a few local tools
built to manage that work.

The primary mode is **autonomous solving**: receive a challenge, identify its
category, invoke the matching skill (`/ctf-pwn`, `/ctf-web`, `/ctf-crypto`,
`/ctf-forensics`, `/ctf-reverse`, `/ctf-osint`, `/ctf-misc`, `/solve-challenge`),
exploit it, print the flag, then write `writeup.md` (`/ctf-writeup`).

`AGENTS.md` is the longer-form version of this file and stays authoritative on
per-competition layout details; keep the two in sync when conventions change.

## Layout

Competition directories at the root, each holding category subdirs, each holding
one directory per challenge with its artifacts, solver, and writeup alongside:
`FirstRound/` and `FinalRound/` (CNCC 2026, flags `MPTC{...}`), `CSCV-2026/`,
`BlackHAT/`, `BlackHATCTF/`, `FLAG_YARD/`, `GovWare2026/`, `HTB_CTF/` (embedded
standalone repo, gitignored), `Homes_HTB/`, `HTB_LAB/`, `MetaCTF/`, `PicoCTF/`,
`NULL_ORIGEN/`, `Null_CTF_Final/`, `SCC_CTF/`, `Angkor_CTF/`, `CVE_labs/`,
`vLAB/`, `Test*/`.

Supporting projects (these *are* real code):
- `CTF-Dashboard/` — Flask UI (port 7331) to browse challenges, run solvers with
  live output, track flags/status in gitignored `.ctf-tracker.json`.
- `ctf-platform/` — challenge-hosting/agent platform with Neo4j knowledge graph,
  MCP servers, sandbox; see its `CONTRACTS.md`.
- `CTF_Challenges_Builder/` — authored challenges (Dockerfiles + app + exploit).
- `public/build_blog.py` — renders the combined writeups to static HTML for
  GitLab Pages (the `pages` CI stage).
- `scripts/` — workspace automation: `sync_challenges_neo4j.py`,
  `populate_learning_graph.py`, `jev_triage.py`, `hexstrike_cmd.py`,
  `sync_skills_to_global.py`.

**Preserve the misspelled category names** — they are real paths, not typos to
fix: `Forensice/`, `ReverseEnginner/`. FirstRound reverse challenges are
double-nested under `FirstRound/Forensice/Chall/ReverseEnginner/<challenge>/`;
web challenges are at `*/Web/Chall/<challenge>/`.

## Commands

```bash
pip install -r requirements.txt        # pwntools, pycryptodome, requests, Pillow, monocypher
./verify.sh                            # baseline: py_compile every solver + rerun known-good ones
python3 -m py_compile path/to/solve.py # syntax-check a single solver
python3 CTF-Dashboard/app.py           # dashboard at http://127.0.0.1:7331
python3 public/build_blog.py           # regenerate public/*.html
```

There is no test suite — "testing" a solver means re-running it and confirming
it prints the flag. Single known-good reruns (from the repo root):

```bash
python3 FirstRound/Crypto/AquaraPhotoBomb/solve.py
python3 FirstRound/PWN/SenpaiNoticeMe/solve.py FirstRound/PWN/SenpaiNoticeMe/senpai
```

SageMath and angr are not pip-installable here; install via system packages when
a challenge needs them (`solve.sage`, `FinalRound/ReverseEnginner/EdgeCase/angr_solve.py`).

## Solving conventions

- `solve.py` for recovery scripts, `exploit.py` for active exploit chains, living
  **inside** the challenge directory. Binary challenges take the binary as argv.
- Print the flag: `[+] FLAG: MPTC{...}` — don't only write it to a file.
- Never overwrite original evidence. Derived output goes in `extracted/`
  (gitignored) or `strings.txt`.
- Remote solves: capture request/response immediately, CTFd sessions expire.
  Session state may come from a `CTFD_AUTHORIZATION` env var that is not in the repo.
- A local `flag.txt` is often Docker test data, not the real remote flag — a
  solver counts as *verified* only when a fresh rerun prints the flag.
- Label status honestly: `verified solved`, `probably solved but needs proof`,
  `partial`, `not solved`, `decoy/stale artifact`.
- `CHALLENGES.md` indexes every challenge that has a writeup — update it on a solve.
  Writeup format: **Category**, **Summary**, **Steps**, **Reproduce**, **Flag**.

## Tooling

**HexStrike MCP** (`mcp__hexstrike__*` / `mcp__hexstrike-ai__*`) exposes ~150
security tools over MCP — prefer it over raw Bash for nmap, sqlmap, ffuf,
gobuster, nuclei, checksec, ghidra, radare2, angr, ROPgadget, volatility,
binwalk, exiftool, steghide, hashcat, john. It needs the API server running:

```bash
python3 /home/kali/AI/hexstrike-ai/hexstrike_server.py --port 8888
```

Check `mcp__hexstrike__server_health` before a session. `.mcp.json` also
configures an x64dbg bridge (port 9094); GhidraMCP on 8080 requires Ghidra open
with the plugin.

Subagents in `.claude/agents/` (`crypto-solver`, `pwn-solver`, `web-solver`,
`reverse-solver`, `forensics-solver`, `osint-solver`, `misc-solver`, plus pentest
agents) mirror `.opencode/agents/` and `.codex/agents/`. Skills live in
`.claude/skills/`, mirrored to `.agents/skills/` and the user scope; hashes
pinned in `skills-lock.json`.

## Hygiene

- Never commit secrets: `token`, `.env*`, `SECRETS_local_only.txt`,
  `.claude/settings.local.json`, cookies files are gitignored — keep it that way.
  A GitLab Secret Detection stage runs on push.
- Large evidence (`*.ad1`, `*.mem`, >100MB files listed in `.gitignore`) stays local.
- Everything here targets CTF infrastructure or local artifacts; don't point the
  tools at out-of-scope systems.
- Don't run `git commit`/`push` or other git mutations unless asked.
