---
name: ctf-external-reference-router
description: >
  Routes CTF work to locally mirrored upstream references for web, crypto,
  reverse, pwn, forensics, OSINT, tool selection, and safe third-party skill
  review without replacing the workspace's existing narrow category skills.
metadata:
  user-invocable: "true"
  argument-hint: "<category-and-concrete-problem>"
---

# External CTF Reference Router

First use the matching local category skill. Use this router only when a
concrete, evidence-backed subproblem needs a broader reference or implementation
library. Full source provenance and refresh rules are in
`docs/CTF_EXTERNAL_SOURCES.md`.

| Need | Local source | Action |
|---|---|---|
| Web payload/bypass syntax | `payloads-all-the-things/`, `hacktricks/src/pentesting-web/` | Load `ctf-web-reference-library`; validate a harmless signal first. |
| Crypto implementation | `crypto-attacks/attacks/` | Load `ctf-crypto-attack-library`; prove preconditions and port only needed code. |
| RE/Pwn/Android/PCAP workflow | `dsh-ctf-mode/skills/` | Read only the matching `SKILL.md`/reference; do not install DSH hooks or runtime. |
| OSINT source discovery | `awesome-osint/` | Read its category index and corroborate decisive public facts with primary sources. |
| OT/ICS/SCADA simulator, PLC logic, or industrial PCAP | `awesome-ics-*`, `ot-ics-resource-list/`, `hacktricks/src/industrial-control-systems/` | Load `ctf-ot-ics`; restrict work to supplied CTF artifacts or endpoints. |
| Missing tool decision | `ctf-tools/README.md` | Check whether a tool is already present; install one explicit tool only after need is proven. |
| Large lab evidence collection | `trove-skill/` | Load `ctf-evidence-ledger`. |
| New third-party skill | `penskills/` | Static-scan before review/install; never run an upstream installer by default. |

## DSH Reference Map

```text
dsh-ctf-mode/skills/ctf-web/          web-specific methodology
dsh-ctf-mode/skills/ctf-crypto/       crypto-specific methodology
dsh-ctf-mode/skills/pwn-exploit/      exploit evidence and staging
dsh-ctf-mode/skills/re-triage/        binary artifact triage
dsh-ctf-mode/skills/re-dynamic/       dynamic reverse workflow
dsh-ctf-mode/skills/traffic-analysis/ packet/traffic analysis
dsh-ctf-mode/skills/android-re/       Android reverse workflow
dsh-ctf-mode/skills/ctf-attack-chain/ multi-hop chain modeling
```

Read a file directly, capture the relevant technique in the challenge notes,
and independently reproduce the claim. Do not indiscriminately load an entire
upstream repository into context.
