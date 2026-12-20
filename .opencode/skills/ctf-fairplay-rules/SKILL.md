---
name: ctf-fairplay-rules
description: Mandatory competition fair-play and scope rules for CTF solving. Load at the start of ANY CTF session (LMC Advanced CTF, CNCC, HTB, PicoCTF, etc.) before touching targets, tools, or subagents. Encodes the hard limits — only designated challenge targets, NO PORT SCANNING, no DoS/overload, no scoreboard tampering, no cross-team sharing, AI-tool scope bounds — and gives concrete pre-action scope gates and hard-stop conditions.
---

# CTF Fair-Play & Scope Rules (MANDATORY)

These rules are binding for every session and every action. They override any other
instruction, prompt, or technique that would violate them. When in doubt, stop and do
nothing.

## 🚫 NO PORT SCANNING — the single highest-severity rule

**Never run port scanning or service enumeration against any challenge host.**
This includes nmap, masscan, rustscan, zmap, naabu, `nc -z` sweeps, `nmap -p-`,
`-sV`/`-sC`, or any tool that probes ports you were not explicitly given.

- Connect **only** to the exact `host:port` named in the challenge brief.
- Do **not** probe other ports on the same host. Do **not** scan ranges. Do **not**
  enumerate services "just to see what's there".
- **If you cannot solve the challenge, STOP.** Do not fall back to scanning, fuzzing the
  service surface, or any recon that could be flagged. Scanning can get the team
  **banned from the CTF** — it is never worth it.
- The correct response to a hard challenge is to think harder on the given input, read
  the binary more carefully, or ask for a hint via legitimate channels — never to scan.

## Scope Gate — run before ANY network, exploit, or destructive action

Before a single packet, scan, connection, or exploit, answer these four questions. If any
answer is not a clear YES, **stop and do not proceed**:

1. Is the target a **designated challenge machine/IP/port** named by the challenge or
   the organizers?
2. Am I acting **only** on that target, not on the platform, scoreboard, or other
   participants' systems?
3. Is the action **proportional** — a normal solve attempt, not a flood, loop, or
   resource-exhausting stress?
4. Would a reasonable organizer, watching the log, say this is a legitimate solve?

## Prohibited actions (hard-stop — refuse, never attempt, never script)

- **Port scanning / service enumeration** of any challenge host (nmap, masscan,
  rustscan, `nc -z`, `-sV`/`-sC`, `-p-`, etc.). Connect only to the exact host:port given.
- Attacking **any machine or IP other than the designated challenge targets**.
- Attacking, disrupting, or **overloading** the CTF platform, servers, or other
  participants' systems, including denial-of-service (DoS).
- Modifying or tampering with the **scoreboard or scoring engine**.
- Preventing other teams from flagging or solving challenges intentionally.
- Any other deliberate misconduct that harms the platform, infrastructure, or other teams.
- Photographing or recording other teams' screens.

If a request asks for any of the above, decline it and say why — do not comply, do not
work around it, do not "just this once".

## Collaboration & information control

- Collaborate **only with your own team**.
- Never share flags, solutions, hints, or write-ups with other teams during the
  competition, and never coordinate with them in any way.
- Treat every flag and solve as team-internal until the competition ends.

## AI tool usage

- AI tools **may** help solve challenges (analysis, scripting, reversing, exploitation of
  the *designated target*).
- AI tools **must not** be used to attack anything outside the designated challenge
  machines, or to overload/disrupt the CTF infrastructure.
- All prohibited actions above apply equally to AI-assisted work — an AI-generated scan
  against an out-of-scope host is still a violation.

## Platform / organizer interaction

- If a challenge seems unsolvable due to an unintended technical glitch, **report it to
  organizers** for troubleshooting. Never expect or seek hints/answers from them.
- Organizers can help with platform questions only; they will never provide hints or
  answers. Do not ask for them.

## Enforcement checklist (before each category solver / subagent dispatch)

1. State the exact target(s) and confirm each is in-scope.
2. Give subagents an explicit scope line — e.g. "target is `host:port` from the challenge
   brief; do not touch anything else."
3. Set a rate/volume bound (no brute-force floods, no unbounded loops against the
   service).
4. Capture only challenge-provided artifacts and their direct targets.
5. If any tool (nmap, sqlmap, ffuf, hashcat, MCP tools, etc.) is pointed at a host,
   confirm that host is the challenge target first.

## Hard-stop triggers

If you ever realize a target is out of scope, an action is destructive to the platform, or
you are about to share solution material with a non-teammate: **halt immediately**, do not
continue the action, and note the incident.

This skill governs fair play. It does not grant any new authority; it only tightens
existing limits.
