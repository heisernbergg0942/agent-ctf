---
name: cncc-final-round-router
description: Use for CNCC 2026 FinalRound preparation and solving in /home/kali/Documents/CTF-SanBox/FinalRound. Routes all CTF categories to the right subagents and ctf-* skills, handles empty waiting folders, and defines the first actions when FinalRound challenges arrive.
---

# CNCC FinalRound Router

## Purpose

Use this skill when the user asks to prepare, wait for, triage, or solve
`FinalRound/` challenges. It complements `cncc-challenge-workflow` with a
FinalRound-specific category router.

## Current FinalRound Shape

Expected top-level folders:

- `FinalRound/Crypto/`
- `FinalRound/Forensice/`
- `FinalRound/OSINT/`
- `FinalRound/PWN/`
- `FinalRound/ReverseEnginner/`
- `FinalRound/Team_Work/`
- `FinalRound/Web/Chall/`
- `FinalRound/WriteUP/`

If a category folder is empty, label it `waiting for challenge files`, not
`not solved`.

## Always Load First

1. `cncc-challenge-workflow`
2. The narrow category skill below
3. `ctf-technique-reference` only when the narrow skill is insufficient

## Category Routing

| FinalRound Path | Subagent | Required CTF Skills |
|---|---|---|
| `FinalRound/Crypto/<challenge>/` | `crypto-solver` | `ctf-crypto`, `classical-cipher-analysis`, `rsa-attack-techniques`, `lattice-crypto-attacks`, `symmetric-cipher-attacks`, `hash-attack-techniques` |
| `FinalRound/PWN/<challenge>/` | `pwn-solver` | `ctf-pwn`, `stack-overflow-and-rop`, `heap-exploitation`, `format-string-exploitation`, `binary-protection-bypass`, `kernel-exploitation` |
| `FinalRound/Web/Chall/<challenge>/` | `web-solver` | `ctf-web`, `api-sec`, `auth-sec`, `injection-checking`, `file-access-vuln`, `jwt-oauth-token-attacks`, `sqli-sql-injection`, `nosql-injection`, `xss-cross-site-scripting`, `ssti-server-side-template-injection`, `ssrf-server-side-request-forgery`, `upload-insecure-files` |
| `FinalRound/ReverseEnginner/<challenge>/` | `reverse-solver` | `ctf-reverse`, `code-obfuscation-deobfuscation`, `vm-and-bytecode-reverse`, `symbolic-execution-tools`, `anti-debugging-techniques` |
| `FinalRound/Forensice/<challenge>/` | `forensics-solver` | `ctf-forensics`, `traffic-analysis-pcap`, `memory-forensics-volatility`, `steganography-techniques`, `ctf-malware` |
| `FinalRound/OSINT/<challenge>/` | `osint-solver` | `ctf-osint`, `recon-and-methodology` |
| `FinalRound/Team_Work/<challenge>/` | `ctf-solver` then category subagent | `solve-challenge`, `ctf-misc`, plus category-specific skills from the files |

## Arrival Checklist

When new FinalRound files appear:

```bash
find FinalRound -maxdepth 4 -type f -printf '%p\n' | sort
rg -a -n 'MPTC\{|HTB\{|picoCTF\{|flag\{' FinalRound
find FinalRound -maxdepth 4 -type f -exec file {} \;
```

Then for each populated challenge:

1. Create or update `notes.md`.
2. Record files, hashes, endpoints, ports, credentials, hints, and flag format.
3. Choose the category subagent and narrow skill.
4. Build `solve.py` or `Exploit.py` only after a repeatable path exists.
5. Write `writeup.md` when solved or when a partial milestone is useful.

## Status Language

- `waiting for challenge files`: folder exists but no challenge material yet.
- `triaged`: files read, category and likely path identified.
- `partial`: meaningful exploit or decode milestone reached, no final flag.
- `verified solved`: reproducible solver/output or platform proof confirms flag.

Do not mark an empty FinalRound folder as failed.

