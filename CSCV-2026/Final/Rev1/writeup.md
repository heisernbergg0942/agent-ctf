# REV01 (CSCV 2026 Final Round)

**Status: partial — not solved.** No flag recovered. This writeup documents
everything reverse-engineered so far and exactly where the attempt is
blocked, per the "label status honestly" convention.

## Category
Reverse Engineering (Windows PE, network client, anti-analysis / anti-sandbox)

## Summary

`chall.exe` is a ~15 MB, statically-linked, mingw-built x86-64 Windows PE.
It is **not** packed (section entropy ~5.5-5.9, far from the ~8.0 expected of
packed/encrypted code) and **not** a Go/Rust binary — it's plain C compiled
with mingw-w64, deliberately obfuscated:

- Almost every literal string is XOR-encoded in `.rdata` and decoded on the
  fly by a small helper (`fcn.140001480`).
- Almost every "magic constant" passed around turns out to be a disguised
  small integer (a byte offset/length), obfuscated via a helper
  (`fcn.140001cc7`) that XORs with a `.bss` global seed. That seed is **read
  but never written anywhere in the binary**, so it is always `0`, which
  means the whole "mixing" function collapses to a plain XOR — i.e. a
  cosmetic obfuscation with no real cryptographic effect.
- Almost the entire program's real logic (networking, protocol building,
  what looks like a statically-linked TLS/crypto stack) lives inside **one
  single function** at `0x1409e3bb3` that is ~1.6 MB / 321k instructions /
  741 basic blocks / cyclomatic complexity 319 — i.e. heavy control-flow
  flattening, consistent with the "VM protection / control-flow flattening"
  hint in the task brief. Only `entry0`, the mingw CRT startup
  (`fcn.140001190`), and `main` (`fcn.140002dd9`) are normal-sized functions;
  everything else is swallowed into that one blob, which made full static
  decompilation (even headless Ghidra, given ~9 min before our timeout)
  impractical within the time available.
- Imports are reduced to the bare mingw CRT + `KERNEL32.dll` essentials
  (`Sleep`, `VirtualProtect/Query`, `SetUnhandledExceptionFilter`,
  `TlsGetValue`, critical sections) — no `ws2_32.dll`, no `advapi32`, no
  `GetProcAddress`/`LoadLibrary` in the import table. Those are all resolved
  **dynamically at runtime via API-name hashing** inside the flattened blob
  (confirmed: `ws2_32.dll` and `OpenCL.dll` both appear as decoded strings,
  and `fcn.140002240` resolves exports by hash and reads raw PE-header
  fields out of the loaded `OpenCL.dll` image).

### What `main` actually does (fully reversed, not flattened)

1. `WSAStartup(0x0202, &wsadata)`.
2. Build connection target: `argv[1]`/`argv[2]` override the
   XOR-decoded defaults `"127.0.0.1"` / `"25113"`.
3. `getaddrinfo()` → `socket()` → `connect()`.
4. `LoadLibraryA("OpenCL.dll")` (decoded string). **If this fails, `main`
   silently returns 0 — no network traffic, no output at all.** This is the
   anti-sandbox/anti-analysis gate the task brief warned about: most
   analysis VMs/containers don't have a real GPU/OpenCL runtime installed.
5. On success, `fcn.140002240` hash-resolves a handful of APIs, locates the
   in-memory base of the loaded `OpenCL.dll`, and copies/extracts 4
   `uint32`-sized fields straight out of its `IMAGE_NT_HEADERS64` (raw PE
   header of whatever `OpenCL.dll` happens to be present on the host).
6. It builds a human-readable "device id" string (dash-formatted hex of
   those 4 fields, via a sequence of decoded templates + a tiny
   `write_u32_le`-style helper `fcn.140001cfd`).
7. It assembles an outbound packet:

   | offset | size | content |
   |---|---|---|
   | 0x00 | 4 | PE header field #1 (u32 LE) |
   | 0x04 | 4 | PE header field #2 (u32 LE) |
   | 0x08 | 4 | PE header field #3 (u32 LE) |
   | 0x0C | 4 | PE header field #4 (u32 LE) |
   | 0x10 | 1 | length byte `L`, clamped to `0..0xAF` (175) |
   | 0x11 | L | raw copy of `OpenCL.dll`'s `IMAGE_NT_HEADERS64` bytes |

8. It hands the socket + this buffer + two embedded code-pointers (not data —
   genuine function pointers into the flattened blob, likely callback hooks)
   to the giant function at `0x1409e3bb3` for the actual send/receive.

A separate decoded string `"Intel"` (5 bytes, used near `fcn.140001e28`,
the very first gate in `main` after `WSAStartup`) strongly suggests a CPU
vendor-string (`CPUID` leaf 0) check — i.e. the binary also refuses to run
genuinely on non-Intel/virtualized CPUs, another anti-sandbox layer.

### Live service recon

`ncat --ssl rev01-....sslip.io 1337` answers like a stock Go `net/http`
server (`X-Content-Type-Options: nosniff`, `"404 page not found\n"` body,
`400 Bad Request` for a malformed request line) — i.e. the publicly exposed
endpoint is an **HTTPS/TLS service**, not a raw TCP echo of whatever
`chall.exe`'s custom binary protocol produces. Every common route probed
(`/`, `/verify`, `/api`, `/check`, `/submit`, `/flag`, `/license`,
`/register`, `/health`, `/status`, `/ping`, `/id`, `/hwid`, `/api/verify`,
`/device`, `/beacon`, `/opencl`) returned `404`.

## Follow-up session: live banner + further findings

A coordinator follow-up provided a fresh instance
(`rev01-aab89213c18c.59.153.245.193.sslip.io:1337`) and new intel: the live
server sends an **unsolicited 24-byte binary banner immediately on TCP
connect**, before any client data, e.g.:

```
97c7f58a1d b83744b5a9503035109016f216a03a63099e fe
97c7f58a1d 442234fda2f98d06a934465e14988f09a6e5 fe
```

Re-captured independently (8 fresh connections) and confirmed the exact
structure: **bytes 0-4 are a fixed magic (`97 c7 f5 8a 1d`) on every
connection, byte 23 is always `0xfe`, and bytes 5-22 (18 bytes) vary per
connection** — i.e. `[5-byte magic][18-byte nonce][0xfe terminator]`, not a
pure random blob. Sending back 24 zero bytes, an echo of the banner, the
5-byte magic alone, all-`0xff`, or the reversed banner all produced the same
result: the server never answers further (recv times out) — no
differentiated error behavior was observed from any of these guesses.

**New static finding — a likely embedded shared key.** Revisiting the
4-dword table in `main()` that we'd previously only noted in passing
(`lea rax, section..rdata` indexed by `0..3`, each dword XORed with
`0x5a3c1e78`, and the resulting 16-byte array handed to the giant protocol
function as its 5th argument) and actually computing it:

```
table[0] = 0x90cfa4c6 ^ 0x5a3c1e78 = 0xCAF3BABE
table[1] = 0x5191ee75 ^ 0x5a3c1e78 = 0x0BADF00D
table[2] = 0xa4d14095 ^ 0x5a3c1e78 = 0xFEED5EED
table[3] = 0x8491dea6 ^ 0x5a3c1e78 = 0xDEADC0DE
```

These are classic programmer placeholder magic numbers (two of them,
`0x0BADF00D` and `0xDEADC0DE`, are byte-for-byte the real famous ones; the
other two are one-nibble variants of `0xCAFEBABE`/`0xFEEDFACE`-style
constants) — i.e. this really does look like a deliberately-planted,
statically-recoverable 128-bit key for whatever symmetric scheme protects
the handshake, not a hardware-derived value. **We could not confirm it**:
tried it as an AES-128 key (every word/byte ordering, ECB) and as an RC4 key
against both captured 24-byte banners, looking for the banner's own 5-byte
magic or any low-entropy pattern to fall out of the 18-byte nonce region —
no hits (`CSCV-2026/Final/Rev1/solve.py` prints the raw key words; the AES/
RC4 trial code itself was scratch and not kept, since it produced nothing
positive). This is either the wrong assumption about where/how the key is
used (ECB/RC4 on the *nonce itself* may simply be the wrong operation —
more likely the client is expected to derive a *response* from the nonce
using this key via whatever construction lives inside the flattened blob,
not decrypt the nonce directly), or the key guess is wrong.

**New dynamic finding — the OpenCL.dll gate is not the real blocker.**
Re-ran `chall.exe` under Wine pointed at `127.0.0.1:25113` (local `ncat`
listener) with a full 540-second budget (vs. the ~20-40s windows used
earlier) and traced it end-to-end:
- `connect()` succeeds immediately (this time confirmed truly connected, not
  just `EINPROGRESS`).
- `LoadLibraryA("OpenCL.dll")` succeeds too — and *not* via the fake stub DLL
  we had planted (that one gets opened and then closed/rejected within
  milliseconds) but via **Wine's own bundled stub**,
  `/usr/lib/x86_64-linux-gnu/wine/x86_64-windows/opencl.dll`, which Wine
  transparently provides for any app requesting `OpenCL.dll` by name,
  forwarding to the host's real `libOpenCL.so.1` (in this case Kali's
  software `pocl` implementation). This is a genuinely loaded, deterministic
  PE file we have full access to (`TimeDateStamp=0x6971e3a1`,
  `CheckSum=0x47def`, `AddressOfEntryPoint=0x75a0`, `SizeOfImage=0x3b000` on
  this box) — so the "needs real GPU hardware" theory from the first pass is
  **probably wrong**: the PE-header-reading function (`fcn.140002240`) only
  introspects the loaded module's own header bytes in memory, it never
  actually calls a `clGetPlatformIDs`/`clGetDeviceIDs`-style API, so it
  should succeed under Wine regardless of real GPU presence.
- Despite getting all the way through `connect()` + `LoadLibraryA` +
  PE-header extraction and running the whole program to a clean, voluntary
  exit (`+++ exited with 0 +++`, not killed by our timeout), **the process
  never issued a single `write`/`send`/`sendto`/`sendmsg` on the connected
  socket** — confirmed by tracing just that fd across three independent
  540-second runs. Whatever decides not to transmit happens *inside* the
  1.6MB flattened/MBA-obfuscated function (`0x1409e3bb3`), not at the
  OpenCL/CPU-vendor gates in `main()`.
- A quick look at the first ~150 instructions of that function shows it
  reading the 5th/6th/7th/8th/9th stack-passed arguments (the 16-byte key,
  the id-string pointer, the packet length, the packet buffer pointer, and a
  3rd callback pointer) and immediately running them through the same
  "half-adder via AND/NOT/XOR" MBA pattern we'd seen used for XOR elsewhere
  in the binary, but implementing genuine 32-bit **addition** this time
  (`a+b = (a^b) + 2*(a&b)`, spelled out the long way) — consistent with the
  function computing some kind of checksum/hash over its arguments very
  early, before anything resembling a `send()` call. We did not finish
  tracing this further; at this obfuscation density, manual recovery of
  "why it decides not to send" would need substantially more time than was
  available in this session (realistic estimate: multiple hours to days for
  a function of this size and MBA density, or a proper deobfuscation
  pipeline — see `code-obfuscation-deobfuscation`/`symbolic-execution-tools`
  skills).

**Live oracle lost mid-session.** After our echo/zeros/reverse-byte probing
(7 additional TLS connections in quick succession), the same fresh instance
stopped sending the raw banner entirely — 20 consecutive follow-up
connections all got the plain Go `404` HTTP response instead, both with and
without sending data first. HTTP still works fine on the same host:port.
This strongly suggests a per-source-IP anti-abuse lockout (or a crash/
restart of just the raw-protocol listener) triggered by the malformed
replies, not instance expiry (HTTP keeps responding normally). We were not
able to restore banner access before writing this up. **A fresh instance
(and a more conservative testing cadence — one connection, one banner
capture, done) is recommended for anyone continuing this.**

## Where it's blocked

**Updated after the follow-up session — see above.** The original #1 below
(hardware/driver fingerprint dependence) turned out to be the *wrong*
explanation once we let `chall.exe` run to completion under Wine with a
generous time budget: `LoadLibraryA("OpenCL.dll")` and the PE-header
extraction both succeed fine (via Wine's own bundled `opencl.dll` stub), the
program runs all the way through to a clean voluntary exit, and it *still*
never sends a single byte on the connected socket. So the real blocker is
not "we lack the organizers' exact OpenCL.dll" — it's that whatever decides
not to transmit lives inside the 1.6MB flattened/MBA function itself, which
we have not finished reversing. Keeping the original notes below since the
Wine-latency observation (point 2) may still be *a* contributing factor
even if it isn't *the* root cause:

1. ~~**Environment dependence.**~~ *(superseded — see "Follow-up session"
   above)*. Originally theorized the handshake needed the organizers'
   exact `OpenCL.dll` bytes; disproved by running to completion under Wine
   with its own bundled stub and seeing the same "never sends" outcome.
2. **Dynamic execution under Wine is slow/non-deterministic in ways that
   complicate analysis**, even though it is not the root blocker:
   - Built a disposable `WINEPREFIX` and ran the binary under `strace`.
     Confirmed it does real work: `WSAStartup`-equivalent, real DNS
     resolution of the sslip.io hostname, a real `connect()` to
     `59.153.245.193:1337` (and separately to `127.0.0.1:25113` with a
     local `ncat` listener standing in), and (in later, longer runs)
     successful `LoadLibraryA("OpenCL.dll")` + PE-header extraction.
   - In short test windows (20-40s) the socket would get closed ~100-150ms
     after `connect()` with zero bytes exchanged, which we initially
     mis-read as a hardcoded anti-sandbox connect-timeout. With a full
     540-second budget the program instead runs to a **normal, voluntary
     exit** (`+++ exited with 0 +++`) — so it's not a timeout/crash, it's a
     real conditional inside the flattened function choosing not to send.
   - First cold run also revealed a large one-time Wine fontconfig
     cache-build delay (~17s) that made early attempts look like total
     silence; a red herring, not part of the binary's own logic.
3. **Full static/dynamic recovery of the 1.6MB flattened, MBA-obfuscated
   function (`0x1409e3bb3`)** that contains the actual protocol/send logic
   (and, per the follow-up, whatever gate stops it from sending) was not
   completed. Headless Ghidra auto-analysis did not finish in ~9 minutes
   before our timeout; manual disassembly of just the first ~150
   instructions already shows real 32-bit addition spelled out the long way
   via AND/NOT/XOR (`a+b = (a^b) + 2*(a&b)`) on the function's own
   arguments (key pointer, id-string pointer, packet length/buffer,
   callback pointer) — i.e. genuine MBA obfuscation on top of the control-
   flow flattening, not just cosmetic constant-hiding. Properly recovering
   "why it doesn't send" needs either much more time, IDA/Binary Ninja (may
   handle the 321k-instruction function better than Ghidra did here), or a
   symbolic-execution/deobfuscation pass per the `code-obfuscation-
   deobfuscation` and `symbolic-execution-tools` skills.

## Reproduce

```bash
python3 CSCV-2026/Final/Rev1/solve.py <path-to-chall.exe>
```

This prints the decoded embedded strings, demonstrates that the "mixing"
obfuscation is always a plain XOR, and prints the reconstructed outbound
packet layout. It intentionally does **not** print a flag — see "Where it's
blocked" above.

## Suggested next steps (for a follow-up attempt)

- Run `chall.exe` on **real Windows hardware** (ideally with a genuine Intel
  CPU and a real `OpenCL.dll` from GPU vendor drivers installed) with network
  access to the live `sslip.io` endpoint, and capture the actual TLS/TCP
  traffic with Wireshark on that host (Wine's socket emulation in this
  sandbox is not faithful enough for this binary's timing-sensitive connect
  logic).
- Finish decompiling `0x1409e3bb3` with a longer Ghidra budget (or Binary
  Ninja / IDA, which may handle the 321k-instruction flattened function
  faster), focused specifically on what it does with the two embedded
  function-pointer "callbacks" (`0x140001fb2`, `0x140001ff2`) and the 4-dword
  "key" array XORed from a `.rdata` table with `0x5a3c1e78` — these, plus the
  packet described above, are everything needed to fully emulate the
  handshake in Python without Windows at all.
- If a fresh live instance is available, try fuzzing further HTTP paths/
  methods (`POST`, `PUT`) and content types against the Go server, since the
  `404`s so far only ruled out the exact-path common guesses, not a
  different HTTP verb or a WebSocket upgrade.

## Flag

Not recovered.
