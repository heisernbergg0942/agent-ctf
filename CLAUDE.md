# 

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a **CTF solving agent** workspace for the **CNCC 2026** competition. The primary mode of operation is autonomous: Claude Code acts as the agent, receives a challenge, selects the appropriate skill, and works toward a flag with minimal human intervention. Challenges are organized by category, each in its own subdirectory, and are populated as the competition progresses.

When given a challenge, the agent should:
1. Identify the category and invoke the matching skill (e.g. `/ctf-pwn`, `/ctf-web`)
2. Enumerate, analyze, and exploit autonomously
3. Submit or print the flag when found
4. Optionally invoke `/ctf-writeup` to document the solution

## Repository Structure

```
CNCC-2026/
├── Crypto/          # Cryptography challenges
├── Forensice/       # Forensics challenges (note: intentional typo in dir name)
├── OSINT/           # Open Source Intelligence challenges
├── PWN/             # Binary exploitation challenges
├── ReverseEnginner/ # Reverse engineering challenges (note: intentional typo in dir name)
└── Web/             # Web exploitation challenges
```

Each challenge typically lives in its own subdirectory within the relevant category folder.

## HexStrike MCP Server

The HexStrike MCP server runs at `http://127.0.0.1:8888` and exposes 69 tools across all CTF categories. **Always prefer MCP tools over raw Bash commands** — they handle output formatting, error recovery, and process tracking automatically.

Check server health before starting a session:
```
mcp__hexstrike__server_health
```

### MCP Tools by Category (confirmed available)

| Category | Available Tools |
|----------|----------------|
| **Network / Recon** | nmap, masscan, arp-scan, dnsenum, fierce, httpx, subfinder, amass, theharvester, nbtscan |
| **Web Security** | sqlmap, ffuf, gobuster, dirb, dirsearch, feroxbuster, nikto, wfuzz, wafw00f, wpscan, burpsuite, nuclei |
| **Binary / RE** | gdb, ghidra, radare2, objdump, strings, checksec, angr, binwalk, xxd |
| **Exploitation** | msfconsole, msfvenom, metasploit modules, hydra, responder |
| **Password** | hashcat, john, hash-identifier, ophcrack |
| **OSINT** | recon-ng, spiderfoot, theharvester, katana, subfinder, amass |
| **Forensics** | volatility, wireshark, tshark, tcpdump, exiftool, steghide, zsteg, binwalk, autopsy, photorec, testdisk, scalpel |
| **SMB / AD** | enum4linux, smbmap, rpcclient, nxc (netexec), evil-winrm |
| **Wireless** | airmon-ng, airodump-ng, aireplay-ng, aircrack-ng, kismet |
| **AI-Assisted** | ai_generate_payload, ai_vulnerability_assessment, ai_reconnaissance_workflow, ai_generate_attack_suite, create_attack_chain_ai |

### Key MCP Invocation Patterns

```
# Recon
mcp__hexstrike__nmap_scan          target, ports, scan_type
mcp__hexstrike__subfinder_scan     domain
mcp__hexstrike__httpx_probe        targets

# Web
mcp__hexstrike__sqlmap_scan        target, level, risk
mcp__hexstrike__ffuf_scan          url, wordlist
mcp__hexstrike__nuclei_scan        target, templates

# Binary
mcp__hexstrike__checksec_analyze   binary_path
mcp__hexstrike__ghidra_analysis    binary_path
mcp__hexstrike__gdb_analyze        binary_path, commands

# Forensics
mcp__hexstrike__volatility_analyze image_path, plugin
mcp__hexstrike__binwalk_analyze    file_path
mcp__hexstrike__strings_extract    file_path

# Password
mcp__hexstrike__hashcat_crack      hash, mode, wordlist
mcp__hexstrike__john_crack         hash_file, wordlist

# Reporting
mcp__hexstrike__create_scan_summary        results
mcp__hexstrike__create_vulnerability_report findings
```

## Tooling Available on This System (Kali Linux)

Use these directly via Bash when MCP is unavailable or for quick one-liners.

### Binary Exploitation / PWN
```bash
pwn template --host <host> --port <port> > exploit.py
checksec ./binary
ROPgadget --binary ./binary
```

### Cryptography
```bash
python3 -c "from Crypto.Util.number import *; ..."
sage
hashcat -m <mode> hash.txt wordlist.txt
john --wordlist=/usr/share/wordlists/rockyou.txt hash.txt
```

### Web
```bash
sqlmap -u "http://target/" --dbs
ffuf -u http://target/FUZZ -w /usr/share/wordlists/dirb/common.txt
curl -v -X POST http://target/ -d "data=..."
python3 -m http.server 8080
```

## Workflow

When starting a new challenge, create a subdirectory for it:
```bash
mkdir -p Web/challenge-name && cd Web/challenge-name
```

For PWN challenges, the typical pwntools script skeleton:
```python
from pwn import *

context.binary = elf = ELF('./binary')
libc = ELF('./libc.so.6')  # if provided

# p = process('./binary')
p = remote('host', port)

# ... exploit logic ...

p.interactive()
```

For Python crypto solve scripts, use `pycryptodome` (`from Crypto.X import Y`) and `SageMath` for math-heavy tasks.

## Skills Available

### Core CTF Skills

| Skill | Purpose |
|-------|---------|
| `/ctf-pwn` | Binary exploitation — buffer overflows, heap bugs, ROP chains, ret2libc, shellcode, kernel exploits, seccomp bypass |
| `/ctf-crypto` | Cryptography challenges |
| `/ctf-web` | Web exploitation |
| `/ctf-forensics` | Disk, memory, and network forensics |
| `/ctf-reverse` | Reverse engineering binaries |
| `/ctf-osint` | Open Source Intelligence |
| `/ctf-writeup` | Generate writeups after solving |
| `/ctf-ai-ml` | AI/ML security challenges |
| `/ctf-misc` | Miscellaneous CTF challenges |
| `/ctf-malware` | Malware analysis challenges |
| `/solve-challenge` | General CTF challenge solver |

### Supporting Skills by Category

| Skill | Category | Relevance |
|-------|----------|-----------|
| `/sqli-sql-injection` | Web | SQL injection |
| `/xss-cross-site-scripting` | Web | XSS |
| `/path-traversal-lfi` | Web | LFI/path traversal |
| `/ssrf-server-side-request-forgery` | Web | SSRF |
| `/ssti-server-side-template-injection` | Web | SSTI |
| `/format-string-exploitation` | PWN | Format string bugs |
| `/heap-exploitation` | PWN | Heap techniques |
| `/stack-overflow-and-rop` | PWN | Stack/ROP |
| `/rsa-attack-techniques` | Crypto | RSA attacks |
| `/hash-attack-techniques` | Crypto | Hash attacks |
| `/steganography-techniques` | Forensics | Steganography |
| `/memory-forensics-volatility` | Forensics | Volatility memory analysis |
| `/traffic-analysis-pcap` | Forensics | PCAP analysis |
| `/symbolic-execution-tools` | Reverse | angr/Z3 symbolic execution |
