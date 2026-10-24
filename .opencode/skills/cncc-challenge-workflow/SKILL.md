---
name: cncc-challenge-workflow
description: Use for CNCC 2026 challenge solving in /home/kali/Documents/CTF-SanBox when triaging, exploiting, verifying, or writing up FirstRound, FinalRound, PicoCTF, or HTB_CTF challenges. Enforces repo path quirks, proof hygiene, solver artifact conventions, and verified/partial status labeling.
---

# CNCC Challenge Workflow

## Start Here

1. Identify the challenge root and category from the path.
2. Read every file in the challenge root before deep exploitation.
3. Check existing status in `FirstRound/WriteUP/verification_status_2026-06-28.md` when working under `FirstRound/`.
4. Try low-cost checks first, then choose a category skill or subagent.
5. Keep artifacts self-contained in the challenge directory.

## Path Rules

- Preserve misspelled category names: `Forensice/` and `ReverseEnginner/`.
- FirstRound reverse challenges live under `FirstRound/Forensice/Chall/ReverseEnginner/<challenge>/`.
- Web challenges normally live under `*/Web/Chall/<challenge>/`, except imported HTB folders may have their original nesting.
- Treat newline-containing paths as real state until deliberately cleaned.
- Do not move or overwrite original challenge evidence.

## Low-Cost Triage

Run the relevant first-pass checks before spending time on complex exploitation:

```bash
find <challenge-dir> -maxdepth 2 -type f -printf '%p\n'
file <challenge-files>
rg -a -n 'MPTC\{|HTB\{|picoCTF\{|flag\{' <challenge-dir>
strings -a <binary-or-blob> | head -200
```

For web source, also check routes, configs, secrets, templates, auth middleware,
debug flags, uploads, `.git`, backups, `robots.txt`, and `sitemap.xml`.

For pwn binaries, start with:

```bash
file ./chall
checksec ./chall
strings -a ./chall | grep -iE 'flag|MPTC|HTB|pico'
```

For reverse and forensics, prefer non-destructive derived output such as
`strings.txt`, `decompiled_notes.md`, `extracted/`, `hash.txt`, and
`cracked.txt`.

## Solver Artifacts

- Use `solve.py` for general recovery.
- Use `Exploit.py` or `exploit.py` for active exploit chains.
- Put scripts beside challenge evidence unless the folder already has a stronger local convention.
- Use Python 3, four-space indentation, descriptive constants, and `argparse` for target-specific values.
- Print recovered flags exactly as:

```text
[+] FLAG: MPTC{...}
```

Accepted observed formats are `MPTC{...}`, `HTB{...}`, `picoCTF{...}`, and
`flag{...}`.

## Verification Labels

Use explicit status language:

- `verified solved`: local solver prints the flag, binary verification passes, platform proof exists, or the decode is fully reproducible from artifacts.
- `probably solved but needs proof`: strong writeup/solver evidence exists, but no fresh rerun or platform proof is available.
- `partial`: exploit or analysis reaches a meaningful milestone but not the final flag.
- `not solved`: no current path to a flag.
- `decoy/stale artifact`: local `flag.txt` or Docker flag exists but is not trusted as the real challenge flag.

Never count `flag.txt` alone as a verified solve.

## Writeup Contract

Every solved challenge should have `writeup.md` with:

- Category
- Summary
- Steps
- Reproduce
- Flag

Include concrete commands and only necessary output. For remote web or pwn
challenges, capture request/response or exploit output immediately because
sessions and services expire.

## Delegation Discipline (learned 2026-10-16: 5 parallel subagents, 4/23 flags, 2 stalled >1hr, 1 dead instance)

Subagents are a scout for the abstract remainder, not a substitute for solving. Cold-starting
a fresh agent on a whole challenge directory wastes its first N calls rediscovering context
you already read, and it has no sense of a live clock.

1. **Recon it yourself first.** Open every file in the challenge root, run the low-cost
   triage commands above, and identify the concrete sub-question (which oracle, which byte
   offset, which math primitive) before dispatching anything. Never hand a cold directory
   and "solve this" to a subagent as step one — that is how REV01 spent 115 calls on Ghidra
   setup and CRYPT02 looped for 75 minutes with nothing to show.
2. **Live/remote instances die faster than agents finish.** rCTF/FlagYard-style instances
   expire in 10–45 minutes; a background subagent call can run 60–120 minutes uninterrupted.
   If the target is a live URL/socket with a TTL, solve the live interaction yourself
   (get the leak, forge the cookie, pop the shell) and delegate only the offline piece
   (crypto derivation, static RE, firmware parsing) that survives instance expiry.
3. **Give every dispatch an explicit budget in the goal text**, e.g. "stop and report
   after ~20 tool calls or 15 minutes even if incomplete; do not loop indefinitely on
   brute force." Agents without a stated budget default to grinding until the harness
   kills them, and you get `status=interrupted` with zero summary instead of a usable
   partial result.
4. **One sub-question per dispatch, not "solve the whole challenge."** Fan-out works when
   each task is independent and scoped (e.g. "derive the IV for this known plaintext"),
   not when five agents each restart full recon on five different challenge trees in
   parallel — that multiplies the cold-start cost instead of parallelizing real work.
5. **Treat every returned summary as unverified until you reproduce it.** A subagent
   claiming "exploit chain fully functional" while the live instance expired mid-run is a
   real thing that happened (WEB01) — it's not lying, but its confidence is not proof.
   Re-run the solver against the current instance yourself before reporting a flag found.
6. **If an agent reports `status=interrupted` with no summary, don't re-dispatch the
   identical task** — read its last partial output (or the transcript path it gives you)
   first and either continue from that checkpoint or switch to doing it directly.

## Delegation Map

- Crypto: `crypto-solver`, `ctf-crypto`, `crypto-prng`, `rsa-attack-techniques`, `lattice-crypto-attacks`
- Pwn: `pwn-solver`, `ctf-pwn`, `stack-overflow-and-rop`, `heap-exploitation`, `format-string-exploitation`
- Web: `web-solver`, `web-pentest-agent`, `ctf-web`, API/auth/injection/file-access skills
- Reverse: `reverse-solver`, `ctf-reverse`, `reverse-pwn`, `vm-and-bytecode-reverse`, `code-obfuscation-deobfuscation`
- Forensics: `forensics-solver`, `ctf-forensics`, `forensics`, `traffic-analysis-pcap`, `memory-forensics-volatility`, `steganography-techniques`
- OSINT: `osint-solver`, `ctf-osint`, `recon-and-methodology`
- Misc/team: `general`, `ctf-misc`, `solve-challenge`, `ctf-technique-reference`

