# Hidden Flag / Ghost Command Level 2

## Category

Malware Analysis / Reverse Engineering / PowerShell Obfuscation

## Summary

The challenge hides the real flag behind several static layers: a large
PowerShell script, a second PowerShell payload, a PyInstaller executable, and a
dead-code Python function named `__recover_pink_grave`. The visible
`decrypted_flag()` function is a decoy; the real flag is recovered by decoding
the `pink_grave` payload.

## Tools Used

- `unzip` / Python `zipfile` to extract the challenge archive
- Python `base64` and XOR loops to decode PowerShell layers
- PyInstaller `CArchiveReader` to extract embedded bytecode
- Python `marshal` / code-object inspection to identify hidden functions
- A short Python solver to reverse the final `pink_grave` transform

## How I Read The Code

First I did not execute the PowerShell or EXE. I treated them as malware-style
artifacts and unpacked them statically.

The outer PowerShell script contains a large Base64 blob named `$fog` and a key
made from character codes:

```text
khmaoch_cute
```

The script decodes `$fog`, XORs it with that key, converts it to text, and runs
it as another PowerShell script. That told me the first layer was only a loader.

The second PowerShell script writes `pink_grave.txt`, decodes another large
Base64 blob, XORs it with the same key, writes a temporary EXE, runs it, and
then deletes it. That told me the EXE was the real payload and `pink_grave.txt`
was likely input data for it.

After extracting the EXE, PyInstaller metadata exposed an embedded Python module
named `ghost`. The top-level constants revealed two important keys:

```text
khmaoch_cute
pink_grave
```

The Python code has a fake function:

```text
decrypted_flag()
```

That function only prints a decoy message. The real function is:

```text
__recover_pink_grave()
```

It is defined but not called by `main()`, so the flag is hidden in dead code.

## What Failed First

Running or reading the visible program path only reaches the ghost message and
the decoy text. That does not decrypt the flag.

The important pivot was to inspect the unused function instead of trusting the
function name `decrypted_flag()`.

## Decryption Logic

The hidden function Base64-decodes `pink_grave`, XORs each byte with two cyclic
keys and a position-dependent byte, then reverses the whole output.

```python
out.append(v ^ key1[i % 12] ^ key2[i % 10] ^ ((i * 17 + 3) & 255))
flag = bytes(out)[::-1].decode()
```

## Reproduce

Run the full static extraction chain:

```bash
python3 Team_Work/Ghost_Command_level2/solve_ghost_command.py
```

Important output:

```text
[+] Extracted challenge zip
[+] Layer 1 decrypted -> .../extracted/layer2.ps1 (17734429 bytes)
[+] pink_grave b64 length: 7723544
[+] ghost_payload b64 length: 9827262
[+] ghost_payload.exe saved (7370444 bytes)
[+] Extracted ghost.pyc (3653 bytes)
[+] Loaded code object: <module>
    code: decrypted_flag
    code: __recover_pink_grave
    code: dump_pink_grave
    code: ghost
    code: main
[+] Decrypted pink_grave -> .../extracted/ghost_cr.mp4 (5792657 bytes)
[+] File starts with MP4 ftyp signature
```

Run the short flag solver:

```bash
python3 Team_Work/Ghost_Command_level2/solve.py
```

Output:

```text
[+] FLAG: MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}
```

## Flag

```text
MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}
```
