---
description: "Detailed CTF technique reference — category-specific exploits, chains, and tool commands"
---

# CTF Technique Reference

Loaded when the agent needs offloaded category techniques or cross-category attack chain patterns.

---

## Crypto

```
Nonce reuse    → AES-CTR XOR cancel ciphertexts → plaintext XOR
Smooth order   → Pohlig-Hellman DLP (CRT combine residues)
Broadcast RSA  → 3+ messages same plaintext → Hastad cube root
Partial key    → Coppersmith small_roots when unknown < N^(1/4)
Custom cipher  → Feistel invert: reverse rounds, undo S-box/prefix/suffix/XOR
Adler-32/CRC   → GF(2) linearize → Gaussian elimination on choice bits
Key hint       → Brute suffix of known length, decrypt with custom AES
```

---

## PWN

```
ret2win        → Offset calc → overwrite RIP → win function
Format string  → %n$p leak PIE → %n$s arbitrary read → %n%n arbitrary write
ret2libc       → Leak libc via GOT/unsorted bin → system("/bin/sh")
FSOP (modern)  → scanf into stdout/stderr FILE → forge _IO_wfile_jumps
                 → _IO_wdoallocbuf calls system("$0")
Heap chain     → UAF → unsorted bin leak → tcache poison → __free_hook = system
One-gadget     → Constraints: rbx=0, rcx=0, [rsp+0x50]=NULL
Kernel         → UAF → type confusion → arb K R/W → sidt leak KASLR
                 → overwrite modprobe_path → root exec
5-byte shell   → 0xe8 call back to main → 0xe9 jmp to one-gadget
                 brute pid&7 (8 attempts)
```

---

## Web

```
NoSQL injection → $ne/$nin/$regex operator objects bypass auth
SSTI            → leak context vars, not just RCE
JWT alg:none    → unsigned token bypass
JWT HS256 empty → forge token with key=b""
YAML deser      → !!python/object/apply blocked but !<tag:yaml.org,...> bypasses
CSP bypass      → Google Discovery JSONP: callback=IIFE exec under script-src
Cookie bypass   → Framework signing may not reject unsigned cookies
ZIP symlink     → decompress follows symlinks → overwrite config
PHP unserialize → POP chains with reference-based state flipping
Race condition  → Async cleanup after extraction → read before delete
GraphQL         → Introspection → hidden mutations → custom deser resolvers
```

---

## Reverse Engineering

```
Binary constants → extract S-box/round keys near success string in .rodata
VM bytecode      → static extract → reimplement ops in Python
Feistel cipher   → decrypt by reversing round order:
                    undo XOR key → undo suffix accum → undo prefix → inv S-box
CFB keystream    → SHA256(seed) XOR with prev-byte chaining
Godot mobile     → decompile .dll (C#) or reverse .so (GDExtension)
                   SplitMix64/PCG PRNG invert via modular inverse
Custom VM        → extract opcodes from .rodata → reimplement → brute input
Modified UPX     → run under Wine → dump from /proc/<pid>/mem
PyInstaller      → pyinstxtractor + uncompyle6/pycdc → recover constants
```

---

## Forensics

```
Windows minidump → strings for creds, WMI names, injected DLLs, C2 config
PCAP analysis    → tshark -Y filter + follow HTTP/TLS streams
Git archaeology  → git fsck --unreachable --no-reflogs → dangling commits
Registry         → NTUSER.DAT: 7-Zip PathHistory, ArcHistory, FolderHistory
Memory forensics → Volatility: linux_keyring, dm-crypt keys, WireGuard keys
LUKS             → volume key from memdump → cryptsetup --master-key-file
WireGuard        → private key + preshared from mem → decrypt UDP stream
DLL side-load    → Procmon PML → UPX unpack → RC4 decrypt
Multi-source     → correlate memdump + PCAP + disk image + registry
```

---

## Mobile

```
Godot 4 C#      → assets/.godot/mono/publish/ .dll
                  decompile with ILSpy/dnSpy → extract Mix/SplitMix
Godot GDExtension → native .so with method registration table
APK extraction  → apktool d, jadx-gui, check AndroidManifest.xml
```

---

## Cloud

```
DynamoDB        → scan with filter-expression for LIVE/ACTIVE rows
STS assume-role → check ExternalId requirement
S3 versioning   → older versions may have unredacted data (KMS-encrypted)
KMS decrypt     → aws kms decrypt
CloudTrail      → lookup-events → IP transition → user-agent → denied actions
```

---

## ICS

```
Modbus/TCP      → scan registers (function 3/4) across units 1-247
HMI headers     → spoofable: X-Engineering-Station, X-Requested-With
Ladder logic    → permissives, latches, timers are the constraints
Process dyn     → timing of drain/vent affects seal window
```

---

## Quantum

```
Simon's alg     → H^n · U_f · measure · L · measure; L=H gives orthogonal y
Bell state      → |Φ+⟩ → perfect Z/X correlation → defer basis choice
CSS subspaces   → SHA256→parity-check→nullspace→CNOT circuit
```

---

## Cross-Category Attack Chains

| Chain | Example |
|---|---|
| SSTI → cred leak → lateral move → flag | KylianDictator |
| BOLA → JWT forge → GraphQL → deser RCE | YamalBio |
| NoSQL bypass → PATCH escalate → admin read | NOSQL-INjection |
| Format string leak → PIE → GOT overwrite | OfftheRecord |
| UAF → unsorted bin leak → tcache poison → __free_hook | The Corroded Crown |
| FILE overwrite → FSOP → shell | The Emptiness Machine |
| Quantum oracle → GF(2) system → secret | The Forged Signet |
| Memdump → key material → decrypt disk + network | Harvesting Severed Threads |
| Modified UPX → Wine dump → native reverse → key | The Salt Crown |
| PyInstaller → decompile → key → decrypt C2 | The Ash-Binder Signature |
| CSRF + ZIP symlink + race → DB overwrite | Archonyx |
| JWT empty key + XSS + type-map + Redis race | Signetry |
| Modbus scan → HMI spoof → ladder → seal | AshVault Interlock |

---

## Multi-Discipline Forensics

```
1. Memory dump → Volatility: pslist, cmdline, netscan, malfind
                 strings for creds/keys/IPs
2. PCAP        → tshark streams for TLS/HTTP/DNS/Modbus/WireGuard
3. Disk image  → LUKS cryptsetup, binwalk, extundelete, python-registry
4. Correlate   → map IPs → match hashes → timeline
```

---

## Quick Reference

```bash
file *; strings * | grep -iE '(flag|ctf|mptc|htb)\{'
checksec --file=./binary
git fsck --full --unreachable --no-reflogs
tshark -r capture.pcap -Y "http.request" -T fields -e http.host -e http.request.uri
vol -f dump.elf linux.bash linux.keyring linux.malfind
python3 -c "from Registry import Registry; r=Registry.Registry('NTUSER.DAT')"
apktool d game.apk  # then check assets/.godot/mono/publish/ for .dll
python3 pyinstxtractor.py binary.elf && uncompyle6 extracted/client.pyc
python3 -c "from pymodbus.client import ModbusTcpClient"
from qiskit import QuantumCircuit, execute, Aer
```