# CNCC Agent And Skill Roster

This file maps the repo-local subagents and skills to CNCC challenge work.

## Primary Agents

| Agent | Path | Use |
|---|---|---|
| `deepseek-ctf` | `.opencode/agents/deepseek-ctf.md` | Default reasoning-heavy CTF agent. |
| `ctf-solver` | `.opencode/agents/ctf-solver.md` | General triage, planning, delegation, solve/writeup loop. |
| `hermes-agent` | `.opencode/agents/hermes-agent.md` | Local Ollama Hermes 3 agent for the five Hermes CTF archetypes. |
| `general` | `.opencode/agents/general.md` | Miscellaneous challenges, glue work, and unusual formats. |

## Category Subagents

| Category | Agent | Skills To Load First |
|---|---|---|
| Crypto | `crypto-solver` | `cncc-challenge-workflow`, `ctf-crypto`, `crypto-prng`, `rsa-attack-techniques`, `lattice-crypto-attacks` |
| Pwn | `pwn-solver` | `cncc-challenge-workflow`, `ctf-pwn`, `stack-overflow-and-rop`, `heap-exploitation`, `format-string-exploitation` |
| Web | `web-solver`, `web-pentest-agent` | `cncc-challenge-workflow`, `ctf-web`, `api-sec`, `auth-sec`, `injection-checking`, `file-access-vuln`, `web-rta` (two-app exam labs) |
| Reverse | `reverse-solver` | `cncc-challenge-workflow`, `ctf-reverse`, `reverse-pwn`, `vm-and-bytecode-reverse`, `code-obfuscation-deobfuscation` |
| Forensics | `forensics-solver` | `cncc-challenge-workflow`, `ctf-forensics`, `forensics`, `traffic-analysis-pcap`, `memory-forensics-volatility`, `steganography-techniques` |
| OSINT | `osint-solver` | `cncc-challenge-workflow`, `ctf-osint`, `recon-and-methodology` |
| Hermes | `hermes-agent` | `cncc-challenge-workflow`, `ctf-web`, `ctf-crypto`, `api-sec`, `file-access-vuln` |
| Mobile | `mobile-pentest-agent` | `cncc-challenge-workflow`, `android-pentesting-tricks`, `ios-pentesting-tricks`, `mobile-ssl-pinning-bypass` |
| Cloud/API | `cloud-pentest-agent`, `api-pentest-agent` | `cncc-challenge-workflow`, `api-sec`, `api-recon-and-docs`, `api-authorization-and-bola` |
| Network/Windows | `network-pentest-agent`, `windows-pentest-agent` | `cncc-challenge-workflow`, `network-protocol-attacks`, `active-directory-*`, `windows-*` |

## MCP Tools

| Tool | Where | Use |
|---|---|---|
| `ctf-neo4j` (`cypher_query`, `list_challenges`, `similar_challenges`, `technique_recommendations`, `graph_health`) | `scripts/neo4j_mcp_server.py`, registered in `.opencode/opencode.json` and `~/.codex/config.toml` | Query the 158-challenge knowledge graph BEFORE cold-solving — call `similar_challenges` or `technique_recommendations` first per the retrieve-first doctrine. If `graph_health` errors, run `docker restart ctf-platform-fastapi-1` (known boot race, see `ctf-platform-neo4j-sync` skill). |

## CLI Tools (installed 2026-09-22, not in hexstrike's inventory)

| Tool | Path | Use |
|---|---|---|
| `angr` (Python) | `python3.13 -c "import angr"` — fixed via `pip install --user --break-system-packages cffi` | Symbolic execution; the `angr` CLI already worked, the Python import needed `_cffi_backend` |
| `libc-database` | `~/tools/libc-database/{get,find,identify,download}` | Identify leaked libc from symbol offsets — `./find printf abc...` or `./identify libc.so.6` |
| `jwt_tool` | `~/.local/bin/jwt_tool` (symlink to `~/tools/jwt_tool/jwt_tool.py`) | Automated JWT alg-confusion/weak-secret/claim-tampering attacks |
| `dalfox` | `~/.local/bin/dalfox` (v3.2.3 static binary) | Fast XSS scanning/param mining — `dalfox url <target>` |
| `volatility3` | `vol` / `volshell` (pipx-installed) | Already present — prefer over vol2/`volatility` for modern memory dumps |



| Skill | Path | Use |
|---|---|---|
| `ctf-fairplay-rules` | `.opencode/skills/ctf-fairplay-rules/SKILL.md` | **Mandatory** fair-play & scope rules: only designated targets, **NO PORT SCANNING**, no DoS/overload, no scoreboard tampering, no cross-team sharing, AI-tool bounds. Load first. |
| `mekonglance-pwn` | `.opencode/skills/mekonglance-pwn/SKILL.md` | LMC Advanced CTF (Mekong Lance) PWN-only session: PWN lane only, no port scanning, checksec→reverse→exploit→remote→writeup loop via `CTF-mekonglance/pwn/_templates/`. |
| `cncc-challenge-workflow` | `.opencode/skills/cncc-challenge-workflow/SKILL.md` | CNCC-specific path rules, proof hygiene, solver/writeup conventions. |
| `cncc-final-round-router` | `.opencode/skills/cncc-final-round-router/SKILL.md` | FinalRound waiting/arrival workflow and category-to-skill routing. |
| `ctf-technique-reference` | `.opencode/skills/ctf-technique-reference/SKILL.md` | Cross-category CTF technique reference and attack chains. |
| `deepseek-ctf/atomic-workflow` | `.opencode/skills/deepseek-ctf/atomic-workflow/SKILL.md` | Human-in-the-loop one-command-at-a-time solving. |
| `deepseek-ctf/crypto-prng` | `.opencode/skills/deepseek-ctf/crypto-prng/SKILL.md` | PRNG and crypto challenge workflow. |
| `deepseek-ctf/forensics` | `.opencode/skills/deepseek-ctf/forensics/SKILL.md` | Forensics challenge workflow. |
| `deepseek-ctf/reverse-pwn` | `.opencode/skills/deepseek-ctf/reverse-pwn/SKILL.md` | Reverse and pwn challenge workflow. |
| `deepseek-ctf/web-exploitation` | `.opencode/skills/deepseek-ctf/web-exploitation/SKILL.md` | Web exploitation workflow. |
| `mi6` | `.opencode/skills/mi6/SKILL.md` | Broad security reference for pentest/security tasks. |
| `web-rta` | `.opencode/skills/skills/web-rta/SKILL.md` | Two-app Web-RTA exam playbook: JWT alg:none -> SQLi -> XXE -> SSRF -> cred leak -> OAuth scope escalation -> OTP brute force (Exam_Web_RTA scenario). |

## Linked Skill Library

`.agents/skills` is a symlink to `/home/kali/.agents/skills`. Use `find -L`
when inventorying it. It contains the detailed security playbooks used by the
category mapping above.

## Operating Rule

For any challenge session:

0. Load `ctf-fairplay-rules` — mandatory, before touching any target, tool, or
   subagent. **Never scan ports.** Run the Scope Gate on every network/exploit action.
0. For tomorrow's LMC Advanced CTF PWN work, load `mekonglance-pwn` (PWN lane only,
   no scanning, workflow + templates).
1. Load `cncc-challenge-workflow`.
2. For `FinalRound/`, load `cncc-final-round-router`.
3. Pick the category subagent from the path and files.
4. Load the narrow category skill before broad references.
5. Create or update `solve.py`/`Exploit.py`, `notes.md`, and `writeup.md`.
6. Label status as `verified solved`, `probably solved but needs proof`,
   `partial`, `not solved`, or `decoy/stale artifact`.
