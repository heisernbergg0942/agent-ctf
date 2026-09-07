# Organizer Writeup — The Human Firewall

**Flag:** `KTORM{Y0U_4R3_D3F1N1T3LY_HUM4N}`

## Design goal

A "hard, human-required" reverse engineering challenge: real static-analysis
difficulty gates a step that only a human can complete (reading a distorted
CAPTCHA), and a debugger-attach gate quietly punishes the obvious dynamic
shortcut. See the honesty note at the bottom — this raises the bar
substantially against both naive scripts and current-generation AI agents,
but "no OCR-capable agent will ever solve this" is not a claim this writeup
makes.

## Layers, in the order a solver hits them

### 1. License-key arithmetic gate

`./human_firewall` refuses to run without a 16-hex-digit argument. The
binary parses it as a `uint64_t x` and computes:

```
t1 = x + C1
t2 = t1 ^ C2
t3 = t2 * C3          (C3 is odd -> invertible mod 2**64)
t4 = rotl64(t3, 29)
result = t4 ^ C4
```

then compares `result` against a stored 64-bit constant. Wrong key →
`Invalid license key.`, no image, exit.

**Solve:** decompile `main()` (Ghidra/IDA/radare2 all render this cleanly
once you recognize `imul`/`xor`/`rol`/`add` against immediate constants).
Read off `C1..C4`, the rotate amount, and the target constant, then invert
each step in reverse order — `xor` and `+` invert directly, multiplication
by an odd constant inverts via its modular inverse mod 2^64
(`pow(C3, -1, 2**64)` in Python). `solver/solve.py` does exactly this.

This step has no partial-credit oracle — the 64-bit comparison is all-or-
nothing, and there's no way to brute-force a 64-bit space, so actually
reversing the arithmetic is the only path in.

### 2. Anti-debug (silent, not a crash)

The correct license key's low 32 bits become the seed for a linear
congruential generator that derives the XOR key for an embedded PNG. Before
that seed is used, `debugger_present()` runs:

```c
long rc = ptrace(PTRACE_TRACEME, 0, NULL, NULL);
if (rc == -1) { /* already traced -> debugger */ }
else { ptrace(PTRACE_DETACH, 0, NULL, NULL); }
```

If a debugger is already attached (`gdb ./human_firewall`), a second
`PTRACE_TRACEME` from the tracee itself fails, and the seed is XORed with
`0xFFFFFFFF` before deriving the image key. There's no error message, no
crash — `captcha.png` is written either way, but under a debugger it's
random-looking garbage instead of a real image. A solver who reversed step
1 correctly but reaches for `gdb ./human_firewall` out of habit gets a
believable-looking captcha.png that doesn't decode to anything, with no
signal pointing at why.

**Solve:** run the binary normally (no debugger attached at launch), or
attach a debugger only *after* the image has already been written to disk,
or patch out/bypass the `ptrace` call if you insist on tracing from the
start.

### 3. The actual human gate

With a correct, un-tampered run, `captcha.png` (260×90) contains an 8-
character string rendered with per-character rotation, color jitter,
background clutter, and a couple of wavy overlaid strokes — enough to
defeat naive OCR pipelines while staying legible to a human at a glance.
This is the step the whole binary exists to gate: there is no way to
script your way to the right answer without either reading the image
yourself or running a vision model capable of reading through the
distortion.

The typed answer is checked via two independent 64-bit FNV-1a passes
(`double_fnv`, basis `FNV_OFFSET_B`) against a hash stored in the binary.
On match, a *second*, independently-keyed hash of the same answer
(`FNV_OFFSET_A`) is computed at runtime and used to XOR-decrypt the flag.
Deliberately: the stored comparison hash and the flag-decryption key are
different one-way functions of the same secret, so reading `EXPECTED_HASH`
out of the binary with `strings`/objdump does not hand you the flag XOR
key — you still need the actual 8-character text.

## Regenerating the handout

```bash
cd build
FLAG='KTORM{...}' python3 gen_captcha.py
bash compile.sh
```

`CAPTCHA_TEXT` and `SECRET_X` (the correct license key) are fixed at the
top of `gen_captcha.py` for reproducible builds; change them for a fresh
instance.

## Honesty note (matches this project's house style)

This is built to be resistant to a scripted, non-interactive solve
attempt and to the laziest dynamic-analysis shortcut (attach gdb, read
memory). It is not a claim that no vision-capable AI agent could ever read
`captcha.png` — a sufficiently capable multimodal model plausibly can. The
actual difficulty stack (arithmetic reversal with no partial oracle,
silent anti-debug corruption, then a genuinely distorted image) is
intended to raise the bar for *both* naive automation and casual human
attempts, consistent with every other challenge in this set: "resistant
to trivial automation," not "AI-proof."
