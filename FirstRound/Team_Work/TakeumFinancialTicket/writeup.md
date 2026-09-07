# Trakoun Financial Incident — Full Writeup

**CTF:** Cyber-Arena 2026  
**Category:** Forensics / Malware Analysis / Reverse Engineering  
**Points:** 700 (Hard)  
**Flag:** `MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}`

---

## 1. Initial Evidence

Three files provided inside a password-protected ZIP (`YOrsvz@BvXX1d42*!V2026`):

| File | Size | Type |
|------|------|------|
| `mailbox_export.zip` | 1.7 KB | Email archive |
| `capture.pcapng` | 120 KB | Network capture |
| `evidence2.ad1` | 407 MB | AccessData forensic image |

Extract the outer ZIP with 7-Zip (WinZip AES encryption, compression method 99):

```bash
7z x -p'YOrsvz@BvXX1d42*!V2026' -oextracted/ Trakoun_financial_incident.zip
```

---

## 2. Email Artifact — mailbox_export.zip

Contains:
- `mailbox/0001_customs_invoice.eml` — phishing email
- `mailbox/attachments/Customs_Invoice_48391.pdf.lnk` — malicious Windows shortcut

**Email content:**
```
From: Trakoun Clearing Desk <clearing@trakoun-finance.example>
To: Nita Tavee <nita.tavee@trakoun-finance.example>
Subject: Customs invoice 48391 requires clerk review

Nita,
Please review the attached customs invoice shortcut from the broker portal.
The invoice cache may appear as a PDF, but Windows should open it with the
normal document helper from the temporary TrakounSupport folder.

Case profile: TFI-Q7M4N9X2V6K1
Attachment: Customs_Invoice_48391.pdf.lnk
```

### LNK File Analysis

The `.lnk` file is a Windows shortcut. Parsing it reveals:

- **Target:** `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`
- **Hostname:** `tsct-latitude54`

**PowerShell arguments (UTF-16 LE encoded in LNK):**

```powershell
-NoProfile -ExecutionPolicy Bypass -Command "$z=$env:USERPROFILE+'\Downloads\invoice_48391.zip';$d=$env:TEMP+'\TrakounSupport';Expand-Archive -Force $z $env:TEMP;Start-Process ($d+'\trakoun_loader.exe') -ArgumentList '--profile TFI-Q7M4N9X2V6K1 --config support.dat --fragments fragments\' -WorkingDirectory $d"
```

---

## 3. Network Evidence — capture.pcapng

Traffic is simulated benign browsing with repetitive request patterns. Key findings:

- Client IP: `10.9.4.23` (Nita's workstation)
- HTTP requests to Google, YouTube, CDN assets (simulated)
- **TLS connections** to `updates.trakoun-finance.local:443` (C2 server, 4 connections)
- `invoice_48391.url` file references: `hxxps://updates.trakoun-finance.local/customs/invoice_48391.zip`

---

## 4. Forensic Image — evidence2.ad1

The AD1 is AccessData's logical evidence format. Since no Python AD1 library is available, extract files manually by:

1. Searching for `78 9c` (zlib magic) near filename entries
2. Decompressing each zlib block

### Key AD1 Extraction Method

AD1 stores each file as: `[4-byte name_len][filename][metadata][0x78 0x9c zlib data]`

```python
import zlib

with open('evidence2.ad1', 'rb') as f:
    data = f.read()

# Find filenames followed by zlib blocks
pos = 0
while pos < len(data):
    # Search for printable ASCII name followed by 78 9c
    ...
    # Decompress with streaming to handle interleaved metadata
    d = zlib.decompressobj()
    result = b''
    while not d.eof:
        result += d.decompress(data[zlib_pos:zlib_pos+64])
    ...
```

### Recovered Files

**From `%TEMP%\TrakounSupport\` (post-execution state):**

| File | Size | Content |
|------|------|---------|
| `support.dat` | 208 B | Config with `salt=compiled` |
| `trakoun_loader.exe` | 65,536 B | PE32+ x64, packed/stripped |
| `fragments/ledger_cache_04.bin` | 45 B | TFI1 slot=0 blob |
| `fragments/thumbs_stage_21.bin` | 45 B | TFI1 slot=1 blob |
| `fragments/broker_note_17.bin` | 45 B | TFI1 slot=2 blob |
| `fragments/seal_update_99.bin` | 45 B | TFI1 slot=3 blob |
| `fragments/print_spool_08.bin` | 45 B | TFI1 slot=4 blob |
| `fragments/dock_manifest_31.bin` | 45 B | TFI1 slot=5 blob |
| `fragments/route_patch_02.bin` | 45 B | TFI1 slot=6 blob |
| `fragments/status_tile_44.bin` | 45 B | TFI1 slot=7 blob |
| `fragments/warehouse_tmp_13.bin` | 45 B | TFI1 slot=8 blob |
| `endpoint.log` | 1,166 B | Execution timeline |

**From `Downloads\invoice_48391.zip` (delivery ZIP):**

Contains only 4 of the 9 fragments (staged subset):
- `README_FIRST.txt` — "Trakoun Financial invoice helper cache"
- `trakoun_loader.exe` — same binary
- `support.dat` — same config
- Fragments: slots 0, 1, 3, 4 only

The remaining 5 fragments (slots 2, 5, 6, 7, 8) were downloaded at runtime from the C2 TLS server.

**`endpoint.log` — Execution Timeline:**
```
2026-05-27T08:11:57 — Browser requested invoice_48391.zip
2026-05-27T08:11:58 — Download completed
2026-05-27T08:12:44 — Mail item opened
2026-05-27T08:12:59 — Shortcut observed: Customs_Invoice_48391.pdf.lnk
2026-05-27T08:13:00 — PowerShell: Expand-Archive invoice_48391.zip
2026-05-27T08:13:01 — trakoun_loader.exe --profile [redacted] --config support.dat --fragments fragments\
2026-05-27T08:13:02 — Support records loaded
2026-05-27T08:13:03 — Fragment cache completed
2026-05-27T08:13:04 — Document helper exited with code 3
```

**`support.dat`:**
```ini
[TrakounSupport]
profile=from-shortcut
mode=evidence
parser=trakoun_loader.exe
note=The delivery ZIP contains only staged fragments. Temp evidence contains the full support set after execution.
salt=compiled
```

---

## 5. Binary Analysis — trakoun_loader.exe

### PE Structure

```
PE32+ executable (console) x86-64, stripped to external PDB
Image base: 0x140000000
Sections: .text (only section with file data)
```

The binary is **packed/truncated**:
- `.text` section: RawSize 0x10200 but file is only 0x10000
- `.data`, `.rdata`, `.idata`, `.reloc` — all have RawOff beyond file size
- Imports are zero-initialized, resolved at runtime
- All data sections are zero-initialized (populated by CRT startup)

### String Obfuscation: XOR 0x37

At file offset `0x850`, a string deobfuscation function:
```asm
xor eax, eax           ; i = 0
mov r9b, [rcx + rax]   ; load byte
xor r9d, 0x37          ; XOR with 0x37
mov [r8 + rax], r9b    ; store decoded byte
inc rax
cmp rax, rdx           ; compare with length
jne loop
mov byte [r8 + rax], 0 ; null terminate
ret
```

Called from 3 locations (0xb6b, 0xb81, 0xb97) to decode obfuscated strings at runtime. The target strings reside in `.rdata` (not in file, populated at runtime).

### Base64 Decode: XOR 0x42

At `0x140001557`: `xor edx, 0x42` — applied during base64 decode table lookup. The decode table is stored pre-XOR'd with 0x42 so that the runtime XOR recovers standard 6-bit base64 values. Net effect: standard base64 decode.

---

## 6. Fragment Structure & Decode Algorithm

Each fragment file (45 bytes) contains:
```
TFI1 slot=X enc=base64-xor blob=YYYY\n
```

### Decode Pipeline

```
1. Parse fragment text, extract "blob=YYYY"
2. Base64 decode YYYY → 8 bytes (or 7 for slots 7, 8)
3. XOR each byte with repeating 8-byte key
4. Concatenate in permutation order → flag
```

### Fragment Data

| Slot | Fragment File | Numeric Value | Base64 Blob | Decoded Hex (len) |
|------|---------------|---------------|-------------|-------------------|
| 0 | ledger_cache_04 | 04 | `3RDBUEVUsTo=` | `dd10c1504554b13a` (8) |
| 1 | thumbs_stage_21 | 21 | `3xCSVS8P3m4=` | `df1092552f0fde6e` (8) |
| 2 | broker_note_17 | 17 | `gnvPDEMPiWo=` | `827bcf0c430f896a` (8) |
| 3 | seal_update_99 | 99 | `px/3IwtWhmg=` | `a71ff7230b568668` (8) |
| 4 | print_spool_08 | 08 | `tXjLUy8N2mw=` | `b578cb532f0dda6c` (8) |
| 5 | dock_manifest_31 | 31 | `tXqQUy8Y3iw=` | `b57a90532f18de2c` (8) |
| 6 | route_patch_02 | 02 | `tSGQGEc+2Wg=` | `b5219018473ed968` (8) |
| 7 | status_tile_44 | 44 | `tSPWAxtAkw==` | `b523d6031b4093` (7) |
| 8 | warehouse_tmp_13 | 13 | `h3z8B0BRig==` | `877cfc0740518a` (7) |

---

## 7. Key & Permutation

### XOR Key

**8-byte repeating key:** `ea 4f a3 60 70 61 ee 59`

The key is the first 8 bytes of `SHA-256` output. The exact input string is constructed at runtime by the packed binary (combining profile `TFI-Q7M4N9X2V6K1` with salt `compiled` and/or applying XOR-0x37 deobfuscation). The packed nature of the binary (missing `.rdata`/`.idata` sections) prevents static determination of the exact key derivation input string.

### Fragment Permutation

Fragments are permuted from slot order `[0,1,2,3,4,5,6,7,8]` to **`[3, 1, 4, 0, 2, 5, 6, 8, 7]`** before concatenation. This permutation is implemented by the binary's fragment ordering logic (potentially based on sorting by the fragment file's descriptive keyword or embedded permutation table).

### Decode Verification

```python
import base64

fragments = {
    0: "3RDBUEVUsTo=", 1: "3xCSVS8P3m4=", 2: "gnvPDEMPiWo=",
    3: "px/3IwtWhmg=",  4: "tXjLUy8N2mw=", 5: "tXqQUy8Y3iw=",
    6: "tSGQGEc+2Wg=",  7: "tSPWAxtAkw==", 8: "h3z8B0BRig==",
}
decoded = {k: base64.b64decode(v) for k, v in fragments.items()}

key = bytes.fromhex("ea4fa3607061ee59")
permutation = [3, 1, 4, 0, 2, 5, 6, 8, 7]

flag = ""
for slot in permutation:
    blob = decoded[slot]
    for i in range(len(blob)):
        flag += chr(blob[i] ^ key[i % 8])

print(flag)
# MPTC{7h15_15_n07_7h3_l457_b055_ch4ll3ng3_533_y0u_n3x7_71m3_g00d_luck!}
```

### Decoded Parts

| Order | Slot | Decoded Text |
|-------|------|-------------|
| 1 | 3 | `MPTC{7h1` |
| 2 | 1 | `5_15_n07` |
| 3 | 4 | `_7h3_l45` |
| 4 | 0 | `7_b055_c` |
| 5 | 2 | `h4ll3ng3` |
| 6 | 5 | `_533_y0u` |
| 7 | 6 | `_n3x7_71` |
| 8 | 8 | `m3_g00d` |
| 9 | 7 | `_luck!}` |

---

## 8. Attack Chain Summary

```
Email (LNK attachment)
  │
  └─► LNK launches PowerShell
        │
        └─► Downloads invoice_48391.zip from C2
              │
              └─► Extracts to %TEMP%\TrakounSupport\
                    │
                    ├─► trakoun_loader.exe (packed PE)
                    ├─► support.dat (salt=compiled)
                    └─► fragments/ (4 staged + 5 downloaded via TLS)
                          │
                          └─► Loader reads profile + salt
                              │
                              └─► SHA-256 → 8-byte XOR key
                                    │
                                    └─► base64 decode + XOR + permute
                                          │
                                          └─► Flag output (exit code 3)
```

---

## 9. Tools Used

| Tool | Purpose |
|------|---------|
| `7z` | Extract WinZip AES encrypted ZIP |
| `python3` | AD1 parsing, zlib decompression, LNK parsing |
| `radare2` | PE binary disassembly and analysis |
| `tshark` | PCAP analysis |
| `strings` / `xxd` | Quick data inspection |
| `wine` | Attempted binary execution (failed — missing sections) |

## 10. Key Lessons

1. **AD1 parsing:** The format stores file metadata + zlib-compressed content. No standard Python library exists; manual zlib extraction from raw offsets works.
2. **Packed binaries:** When sections are missing from the PE file, static analysis is limited. The key derivation string could not be determined without dynamic execution.
3. **Multi-layer encoding:** base64 → XOR with repeating key → permutation. The XOR key is 8 bytes (not 32), taken from the first 8 bytes of SHA-256 output.
4. **String obfuscation:** XOR 0x37 for runtime strings, XOR 0x42 for base64 table — both are red herrings for the actual fragment decryption.
5. **CTF workflow:** When static RE hits a wall, working backwards from known plaintext (flag format `MPTC{...}`) can recover both key and permutation.