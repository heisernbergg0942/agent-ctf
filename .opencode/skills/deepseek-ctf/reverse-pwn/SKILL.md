---
name: deepseek-ctf-reverse-pwn
description: Reverse engineering and binary exploitation with DeepSeek V4 Pro
---

# Reverse Engineering / Pwn — DeepSeek Optimized

DeepSeek V4 Pro is good for logic analysis but weak on dynamic debugging and
multi-tool chains. Prefer static analysis and single-step commands.

## Reverse Engineering Checklist

### Step 1: File identification

```bash
file ./binary | tee ./artifacts/file_info.txt
```

### Step 2: Strings

```bash
strings -n 8 ./binary | tee ./artifacts/strings.txt
strings -n 8 ./binary | grep -i flag | tee ./artifacts/flag_strings.txt
```

### Step 3: Protection check

```bash
checksec --file=./binary | tee ./artifacts/checksec.txt
```

### Step 4: Static disassembly (light)

```bash
r2 -qc 'izz~flag' ./binary | tee ./artifacts/r2_strings.txt
r2 -A -qc 's main; pdf' ./binary | tee ./artifacts/r2_main.txt
```

## Analysis Decision Tree

| Protection | Meaning | Strategy |
|-----------|---------|----------|
| NX off | Stack/heap executable | Shellcode viable |
| PIE off | Fixed load address | Hardcode addresses |
| Canary off | No stack canary | Direct return overwrite |
| RELRO full | GOT read-only | Avoid GOT overwrite |

## Pwn Exploit Template

Generate `./scripts/exploit.py`:

```python
#!/usr/bin/env python3
from pwn import *

TARGET = "target.example.com"
PORT = 1337
# p = process("./binary")
p = remote(TARGET, PORT)

# Step 1: Leak address if PIE/ASLR is on
# Step 2: Build payload
# Step 3: Send payload
# Step 4: Get flag

p.interactive()
```

## Reverse Engineering Template

If the human provides pseudocode or assembly:

1. Identify the input format and length checks.
2. Map each check to a constraint on the input.
3. Solve constraints manually or with Z3.
4. Generate the input string.

## Key Rule

Break multi-file or complex reversing into **single-file analysis steps**. Feed
one file at a time and update state before moving to the next.
