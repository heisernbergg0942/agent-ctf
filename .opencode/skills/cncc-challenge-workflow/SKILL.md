---
name: cncc-challenge-workflow
description: Use for CNCC 2026 challenge solving in /home/kali/Documents/CNCC-2026 when triaging, exploiting, verifying, or writing up FirstRound, FinalRound, PicoCTF, or HTB_CTF challenges. Enforces repo path quirks, proof hygiene, solver artifact conventions, and verified/partial status labeling.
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

## Delegation Map

- Crypto: `crypto-solver`, `ctf-crypto`, `crypto-prng`, `rsa-attack-techniques`, `lattice-crypto-attacks`
- Pwn: `pwn-solver`, `ctf-pwn`, `stack-overflow-and-rop`, `heap-exploitation`, `format-string-exploitation`
- Web: `web-solver`, `web-pentest-agent`, `ctf-web`, API/auth/injection/file-access skills
- Reverse: `reverse-solver`, `ctf-reverse`, `reverse-pwn`, `vm-and-bytecode-reverse`, `code-obfuscation-deobfuscation`
- Forensics: `forensics-solver`, `ctf-forensics`, `forensics`, `traffic-analysis-pcap`, `memory-forensics-volatility`, `steganography-techniques`
- OSINT: `osint-solver`, `ctf-osint`, `recon-and-methodology`
- Misc/team: `general`, `ctf-misc`, `solve-challenge`, `ctf-technique-reference`

