# Ghost Command Level 2 - Writeup

**Challenge:** Ghost Command Level 2
**Points:** 350 (Medium)
**Author:** R?R?
**Category:** Malware Analysis / Reverse Engineering / PowerShell Obfuscation

---

## Description

A strange PowerShell command was found. It only shows U+1F47B (👻 ghost emoji), then disappears without leaving anything useful behind.

---

## Analysis

### Layer 1: Outer PowerShell Script (`ghost_command.ps1`)

The challenge provides a ~13MB PowerShell script. Examining the tail end reveals the deobfuscation logic:

```powershell
$n='Ghost Message'
$k=([char[]](107,104,109,97,111,99,104,95,99,117,116,101)-join '')  # "khmaoch_cute"
$fog=@'
<massive base64 blob - 13MB>
'@
$raw=[Convert]::('From'+'Base64String').Invoke(($fog-replace '\s',''))
$out=New-Object byte[] $raw.Length
for($i=0;$i-lt$raw.Length;$i++){
    $out[$i]=$raw[$i]-bxor[byte][char]$k[$i%$k.Length]
}
$s=[Text.Encoding]::UTF8.GetString($out)
.([scriptblock]::Create($s))
```

The outer script:
1. Defines key `khmaoch_cute` (12 chars)
2. Stores ~13MB of Base64-encoded data in a here-string
3. Decodes Base64 → raw bytes
4. XORs each byte with the key cyclically
5. Converts result to UTF-8 string
6. Executes it as a PowerShell scriptblock

### Layer 2: Inner PowerShell Script

Decrypting yields a second PowerShell script (~9.9MB) that:

1. Writes a small Base64 string to `%TEMP%\pink_grave.txt`:

```powershell
$pink_grave = @'
ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs=
'@
$pink_path = Join-Path $env:TEMP 'pink_grave.txt'
Set-Content -Encoding ASCII -Path $pink_path -Value ($pink_grave -replace '\s','')
```

2. Decodes another massive Base64 payload (XOR with same key `khmaoch_cute`) into a PE executable
3. Writes it to `%TEMP%\ghost_<guid>.exe`
4. Executes it, waits, then deletes it:

```powershell
$ghost_bytes = [Convert]::FromBase64String(($ghost_payload -replace '\s',''))
for ($i = 0; $i -lt $ghost_bytes.Length; $i++) {
    $ghost_bytes[$i] = $ghost_bytes[$i] -bxor [byte][char]$ghost_key[$i % $ghost_key.Length]
}
$ghost_path = Join-Path $env:TEMP ('ghost_' + [guid]::NewGuid().ToString('N') + '.exe')
[IO.File]::WriteAllBytes($ghost_path, $ghost_bytes)
Start-Process -FilePath $ghost_path -Wait
Remove-Item $ghost_path -Force -ErrorAction SilentlyContinue
```

### Layer 3: PyInstaller Executable

The extracted EXE is a **PyInstaller**-compiled Python 3.13 binary (~7MB). Using PyInstaller's `CArchiveReader`, we extract the embedded Python bytecode (`ghost.pyc`).

#### Decompiled Python Source

```python
import base64 as __b
import os as __o

# Key 1: "khmaoch_cute"
__k = bytes([107, 104, 109, 97, 111, 99, 104, 95, 99, 117, 116, 101])

# Key 2: "pink_grave"
__s = bytes([112, 105, 110, 107, 95, 103, 114, 97, 118, 101])

# "ctypes"
__m = ''.join(map(chr, [99, 116, 121, 112, 101, 115]))

# "windll" (reversed "lldniw")
__w = ''.join(reversed('lldniw'))

# "user32"
__u = 'user' + str(32)

__msg = 'U+1F47B'       # ghost emoji
__title = 'Ghost Message'

def __grave_path():
    return __o.path.join(__o.environ.get('TEMP', '.'), 'pink_grave.txt')

def __recover_pink_grave(path=None):
    name = path or __grave_path()
    blob = open(name, 'r', encoding='ascii').read().strip()
    data = getattr(__b, 'b64decode')(blob)

    out = bytearray()
    for i, v in enumerate(data):
        out.append(
            v
            ^ __k[i % len(__k)]              # XOR with key 1
            ^ __s[i % len(__s)]              # XOR with key 2
            ^ ((i * 17 + 3) & 255)           # XOR with position transform
        )

    return bytes(out)[::-1].decode()          # reverse and decode

def decrypted_flag():
    print("sorry! i can't decrytped flag for you 👻")   # Decoy!

def ghost():
    mod = __import__(__m)                     # import ctypes
    box = getattr(getattr(getattr(mod, __w), __u), 'MessageBoxW')
    box(0, __msg, __title, 0)                 # Show "Ghost Message" with 👻

def main():
    decrypted_flag()      # prints the decoy message
    ghost()               # shows the ghost message box

if __name__ == '__main__':
    main()
```

**Key observations:**

- `main()` calls `decrypted_flag()` (decoy) and `ghost()` (shows U+1F47B message box)
- `__recover_pink_grave()` contains the **real decryption logic** but is **never called** by `main()`
- The function XORs the pink_grave.txt content with two keys and a linear transform, then reverses

### Decryption Algorithm

```
For each byte v at index i in the base64-decoded pink_grave content:

    decrypted_byte[i] = v XOR key1[i % 12] XOR key2[i % 10] XOR ((i * 17 + 3) & 0xFF)

Then reverse the entire byte sequence and decode as text
```

Where:
- `key1` = `"khmaoch_cute"` (12 bytes)
- `key2` = `"pink_grave"` (10 bytes)
- Position transform = `(i * 17 + 3) mod 256`

---

## Solution

### Step 1: Decode Layer 1

Extract the Base64 blob from the PowerShell script, decode, and XOR with `khmaoch_cute`.

### Step 2: Decode Layer 2 & Extract EXE

From the decoded Layer 1, extract the `$ghost_payload` Base64 blob, decode, XOR with same key → save as EXE.

### Step 3: Extract Python Bytecode

Use PyInstaller's `CArchiveReader`:

```python
from PyInstaller.archive.readers import CArchiveReader
archive = CArchiveReader('ghost_payload.exe')
ghost_data = archive.extract('ghost')  # 3109 bytes of marshal'd bytecode
```

### Step 4: Reverse the Decryption

Apply the decryption algorithm to `ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs=` (pink_grave.txt content):

```python
import base64

__k = bytes([107, 104, 109, 97, 111, 99, 104, 95, 99, 117, 116, 101])  # "khmaoch_cute"
__s = bytes([112, 105, 110, 107, 95, 103, 114, 97, 118, 101])          # "pink_grave"

pink_b64 = 'ZSpSVBA1ARvy48bRlZCqW2tSXh8bHADrzs7KpZmebU1ZdQoxChDx69LUpLW2YHhLVQocPjs='
data = base64.b64decode(pink_b64)

out = bytearray()
for i, v in enumerate(data):
    out.append(v ^ __k[i % 12] ^ __s[i % 10] ^ ((i * 17 + 3) & 255))

flag = bytes(out)[::-1].decode()
print(flag)
```

### Flag

```
MPTC{more_obfucated_with_khmaoch_cute_is_cool_right?}
```

---

## Summary

This challenge featured three nested layers of obfuscation:

| Layer | Format | Key / Technique |
|-------|--------|-----------------|
| 1 | PowerShell with Base64 + XOR | `khmaoch_cute` |
| 2 | PowerShell with Base64 + XOR → EXE | `khmaoch_cute` |
| 3 | PyInstaller Python EXE → bytecode | Dual XOR + position transform |

The flag was hidden in a function (`__recover_pink_grave`) that was defined but **never called** — a classic dead-code obfuscation technique. The `decrypted_flag()` function printing "sorry! i can't decrytped flag for you 👻" was a decoy to mislead analysts into thinking the flag was unrecoverable.
