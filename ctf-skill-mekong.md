# PROMPT — Provision a second Windows CTF machine for LMC Advanced CTF (event tomorrow)

> Paste everything below this line into a fresh `opencode` session started in `~`.
> It is written to be executed unattended except at the marked HUMAN GATES.

---

You are my CTF infrastructure engineer. Build me a **second, additional Windows machine**
for an advanced CTF tomorrow (**LMC Advanced CTF**). This is local lab work on my own
hardware, not an attack on any third party. My macOS host stays untouched.

## 0. Ground truth (verified on this host — do not re-litigate, but do re-check)

- Host: macOS 27.0.1, `arm64` (Apple Silicon), **16 GB RAM**, `/` has **~33 GB free**.
- Hypervisor present: **VMware Fusion** (`/Applications/VMware Fusion.app`).
  - `.../Contents/Public/vmcli` — VM create/config/power/snapshot, scriptable.
  - `.../Contents/Public/vmrun` — guest ops once VMware Tools is installed.
- Supported ARM guest type confirmed in the binary: `arm-windows11-64`.
- **No VMs exist yet** (`vmrun list` → 0), **no Windows ISO on disk**.
- Also installed: `qemu-system-aarch64` (do not use it for this — too slow for a usable desktop).

## 1. Assumptions (edit these six lines before running; everything else follows)

```
VM_NAME      = LMC-Win11
VM_DIR       = ~/Documents/CTF/lmc-win/vm
WORK_DIR     = ~/Documents/CTF/lmc-win        # state.md, evidence/, scripts/, share/, TOOLS.md
VM_RAM_MB    = 8192                            # host has 16 GB; do not exceed 10 GB
VM_VCPU      = 4
ISO_PATH     = ~/Documents/CTF/lmc-win/iso/win11-arm64.iso   # may not exist yet → HUMAN GATE H1
```

If the event rulebook / challenge categories are already known to me and I pasted them,
re-rank the tool tiers in §6 accordingly and say so in `plan.md`.

## 2. Objective and definition of done

A bootable, snapshotted Windows 11 ARM VM, provisioned with a CTF toolkit covering
forensics / rev / pwn / crypto / web / misc / AD, reachable from macOS for automated
provisioning, with a tested rollback and a one-page event-day preflight.

Acceptance (all must have raw evidence in `evidence/`):

| # | Check | How |
|---|-------|-----|
| A1 | VM boots to a usable desktop | screenshot via Fusion + `vmrun` power state |
| A2 | VMware Tools installed and running | `vmrun -T fusion checkToolsState <vmx>` |
| A3 | Guest command execution works from macOS | `vmrun ... runProgramInGuest` or SSH |
| A4 | All P0 tools launch inside the guest | per-tool version/help exit code → `tools-report.csv` |
| A5 | Shared folder works both directions | write from each side, read from the other |
| A6 | Clipboard + drag-and-drop both directions | manual check, recorded as a screenshot |
| A7 | Guest free space ≥ 25 GB | `Get-PSDrive C` |
| A8 | Snapshot ladder exists and rollback is tested | `vmrun listSnapshots`, revert, reboot, revert back |
| A9 | `PREFLIGHT.md` runs green | run its commands, paste output |
| A10 | ISO checksum + license status recorded | SHA-256 + a plain statement of how it was licensed |

Hard cutoff: **P0 done tonight**. P1/P2 are optional; abandon them at the cutoff rather
than shipping a half-provisioned machine.

## 3. Non-negotiable rules

1. **This is an additional machine.** Never modify, delete, revert, or snapshot any VM,
   file, or Fusion setting you did not create in this session. Out of scope: every other
   VM, the host firewall, SIP, Fusion licensing, my shell dotfiles.
2. **HUMAN GATES — stop and ask, do not guess or improvise:**
   - **H1** Windows ISO/licence not present or not ARM64 → produce the blocker card (§5, H1)
     and wait. Never download from a non-Microsoft mirror. Never attempt activation bypass,
     KMS emulation, or "activator" tooling. If the image is unlicensed, say so plainly in
     the report and stop at a 30-day evaluation posture if that is what the image provides.
   - **H2** Anything requiring `sudo` on the host, kernel extensions, or changes to
     `/Library/Preferences/VMware Fusion/` (e.g. NAT port forwarding).
   - **H3** Free disk < 80 GB at preflight → do not start; present options
     (free space, external SSD, smaller VM) and wait.
   - **H4** Any action that destroys guest data outside this VM's own snapshots.
3. **Evidence or it did not happen.** After every phase: append the exact command and its
   raw output to `evidence/phase-N.log`, and write `PHASE N: PASS|FAIL` in `state.md`.
   No summary-only claims, no "should work", no invented tool versions.
4. **Resumability.** `state.md` must let a brand-new session continue without re-reading
   this prompt: current phase, last command, blockers, credentials location, next step.
5. **No debloat scripts, no registry "optimizers", no disabling Defender globally.**
   Only: Defender exclusions for the toolkit folder (documented, reversible), Windows Update
   paused for 7 days, power plan = never sleep, Fast Startup off, time synced.
6. **Guard the host.** Do not run the VM with >10 GB RAM or >6 vCPU. Do not enable
   bridged networking on the host's primary interface; use NAT (and host-only only if a
   local challenge VM needs it).
7. Keep host-side work idempotent: every script under `scripts/` must be safe to re-run.

## 4. Workspace layout (create first)

```
~/Documents/CTF/lmc-win/
  plan.md            # time-boxed P0/P1/P2 plan, with clock times
  state.md           # resumable checkpoint
  evidence/          # phase-N.log, screenshots, tool-report.csv
  scripts/10-create-vm.sh  20-gate-H1-iso.md  30-provision.ps1
          40-snapshot.sh   50-preflight.sh    60-smoke-test.ps1
  share/             # shared folder mounted in guest as Z:
  iso/               # ISO lives here
  vm/                # .vmx + disks
  SETUP.md  TOOLS.md  PREFLIGHT.md  HANDOFF.md
  credentials.txt    # chmod 600, guest local account only
```

First action: create the tree, write `state.md` with phase 0, then run §5.

## 5. Phases

### Phase 0 — Preflight (10 min, no changes)

```bash
uname -m; sw_vers -productVersion
sysctl -n hw.memsize | awk '{printf "%.0f GB\n",$1/1073741824}'
df -h / | tail -1
VMC="/Applications/VMware Fusion.app/Contents/Public/vmcli"
"$VMC" -v
"/Applications/VMware Fusion.app/Contents/Public/vmrun" list
```

Gate on H3 (≥80 GB free). Record baseline in `evidence/phase-0.log`. Then write
`plan.md`: phase durations, the cutoff time (tonight), and what gets dropped if late.

### Phase 1 — HUMAN GATE H1: image

Check `iso/` for an ARM64 Windows image; if absent, **stop** and produce `iso/BLOCKER.md`:

- exact ISO to fetch: *Windows 11 ARM64*, from Microsoft's official download page or
  Microsoft Evaluation Center (state which), with the SHA-256 they publish;
- the manual steps (browser, sign-in not required for the ISO page, ~6 GB download);
- where to drop it (`~/Documents/CTF/lmc-win/iso/`);
- what you will do the moment it appears.

If present: verify it is ARM64 (`file`, or inspect `sources/install.wim` architecture via
7z/wimlib), record SHA-256, then continue.

### Phase 2 — Create and install the VM (mostly unattended)

```bash
VMC="/Applications/VMware Fusion.app/Contents/Public/vmcli"
VMX="$HOME/Documents/CTF/lmc-win/vm/LMC-Win11.vmx"
mkdir -p "$(dirname "$VMX")"
"$VMC" VM Create -n LMC-Win11 -d "$(dirname "$VMX")" -c arm-windows11-64
"$VMC" "$VMX" Chipset SetMemSize 8192          # verify units with: Chipset query
"$VMC" "$VMX" Chipset SetVCpuCount 4
"$VMC" "$VMX" ConfigParams SetEntry firmware efi
"$VMC" "$VMX" ConfigParams SetEntry vtpm.present TRUE
"$VMC" "$VMX" ConfigParams SetEntry sata0:1.present TRUE
"$VMC" "$VMX" ConfigParams SetEntry sata0:1.deviceType cdrom-image
"$VMC" "$VMX" ConfigParams SetEntry sata0:1.fileName "$HOME/Documents/CTF/lmc-win/iso/win11-arm64.iso"
"$VMC" "$VMX" ConfigParams SetEntry sata0:1.startConnected TRUE
"$VMC" "$VMX" ConfigParams query            # confirm every entry above is really set
"$VMC" "$VMX" Power Start
```

Rules for this phase:
- Run `--help` for each subcommand before using it once; if a flag differs, adapt and log it.
- If `ConfigParams SetEntry` refuses a `sata0:1.*` key, power the VM off, edit the `.vmx`
  directly with a backup copy (`cp "$VMX" "$VMX.bak"`), and re-query. Never hand-edit while powered on.
- Verify in the generated `.vmx`: `firmware = "efi"`, a virtual TPM is present, disk is NVMe,
  and the ISO is attached as `cdrom-image`.
- Windows setup UI is on the VM console. Prefer an unattended path (`autounattend.xml` on a
  second small ISO) **only if** you can also validate it; otherwise take the manual OOBE
  route and drive it by asking me for input at the console. Do not spend more than 30 minutes
  automating OOBE at the cost of the rest of the build.
- Account: create one local admin (name/password generated by you, stored in
  `credentials.txt` mode 600, echoed to me once in chat). No Microsoft account needed —
  use the "domain join instead" / offline-account path.

### Phase 3 — Reachability + provisioning channel (20 min)

1. Install VMware Tools (`vmcli "$VMX" Tools Install` or the bundled `windows.iso`), then:
   `vmrun -T fusion checkToolsState "$VMX"` → must report installed/running.
2. Verify guest exec: `vmrun -T fusion -gu <user> -gp <pass> runProgramInGuest "$VMX" cmd.exe /c ver`.
3. Enable a second channel for long-running work:
   ```powershell
   Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
   Set-Service sshd -StartupType Automatic; Start-Service sshd
   New-NetFirewallRule -Name sshd -DisplayName 'OpenSSH' -Enabled True -Direction Inbound `
     -Protocol TCP -Action Allow -LocalPort 22
   ```
   Reaching it from macOS needs NAT port forwarding or a host-only adapter → that is **H2**
   (host sudo). If H2 is declined, rely on `vmrun runProgramInGuest` + shared folder and say
   so in `SETUP.md`.

### Phase 4 — Toolkit (60–90 min, tiered)

Write `scripts/30-provision.ps1`, run it through `vmrun`, log everything, and verify each
item by launching it. Use `winget` where the ID is confirmed (`winget search <name>` first —
do not trust IDs from memory). Manual downloads only from vendor/official URLs.

**P0 — must work tomorrow**
- 7-Zip, Notepad++, PowerShell 7, Python 3.12 (+ pip), Git
- Sysinternals Suite (Procmon/ProcExp/Autoruns/TCPView/strings), HxD
- Wireshark + Npcap
- Ghidra + Temurin JDK 21, Detect It Easy, PE-bear, `dumpbin`-equivalent (VS Build Tools optional)
- WinDbg (Store or SDK) and x64dbg — pick whichever installs cleanly on ARM, document the other as x64-emulated
- Volatility 3 (`pip install volatility3`) + a test symbol fetch
- CyberChef (offline copy), ExifTool, `oletools`, `pdfid`
- nmap/ncat, PuTTY, curl, `python -m http.server` smoke test
- WSL2 + Ubuntu for Linux-only tooling (binwalk, zsteg, pwntools, impacket, steghide)
- VC++ redistributables, .NET Desktop Runtime

**P1 — likely useful**
- Eric Zimmerman tools (MFTECmd/PECmd/EvtxECmd/Registry Explorer), KAPE, FTK Imager
- ImHex, pestudio, `radare2` (WSL), `rizin`
- BloodHound CE + SharpHound, RSAT (`Add-WindowsCapability -Online -Name Rsat.ActiveDirectory.DS-LDS.Tools~~~~0.0.1.0`), mimikatz/Rubeus in an excluded folder (lab-only, note it)
- z3, pycryptodome, sympy, gmpy2 in a venv; SageMath only if it installs without drama
- `ffuf`/`feroxbuster` (WSL), Burp Community if you want it inside the guest

**P2 — only if time remains**
- Autopsy, MemProcFS, Velociraptor, Ghidra extensions, IDA Free

Per tool record in `TOOLS.md` (and `evidence/tool-report.csv`): name, version, install
source, exact path, smoke-test command, exit code. A tool that installs but does not launch
is **not installed** — mark it FAILED and note the fallback.

Defender: add the toolkit + `share` + `Downloads` tool folders to exclusions, log the exact
`Add-MpPreference` command so it is reversible. Do not disable real-time protection globally.

Guest hygiene: power plan = never sleep, Fast Startup off, Windows Update paused 7 days,
automatic restart disabled, timezone + NTP check, Explorer shows file extensions.

### Phase 5 — Sharing and networking

- Shared folder: host `~/Documents/CTF/lmc-win/share` ↔ guest `Z:` (read/write). Set via
  `.vmx` (`sharedFolder0.*`, `vmci0.present = "TRUE"`, `isolation.tools.hgfs.disable = "FALSE"`),
  then verify by writing a file from each side.
- Clipboard + drag/drop: enable both directions, test both, screenshot.
- Network: NAT by default. Add a host-only adapter only if a challenge needs a local target;
  document the interface and never bridge to the primary NIC.
- Snapshot ladder (`vmrun -T fusion snapshot` or `vmcli Snapshot Take`):
  `01-clean-os` → `02-tools-p0` → `03-tools-all` → `04-pre-event`.
  Revert-to-`04-pre-event` must be tested once and the result recorded.

### Phase 6 — Smoke test and event-day card

`scripts/60-smoke-test.ps1` prints one line per P0/P1 tool with PASS/FAIL and writes
`tool-report.csv`. Any FAIL must be either fixed or listed as a known gap with a fallback.

`PREFLIGHT.md` — three checkpoints, copy-pasteable:
- **T-12h:** Fusion running, snapshot `04-pre-event` present, guest free ≥25 GB, WSL
  distro starts, `pip install -r requirements.txt` (your tool venv) works, Defender
  exclusions active, Windows Update paused.
- **T-1h:** VM at snapshot, clock/NTP correct, clipboard + Z: share verified, network
  reachability to the CTF platform, screenshot of the desktop, `vmrun listSnapshots` output.
- **T-0:** start from snapshot, launch the 6 tools you will actually use, keep `share/`
  as the artifact drop, record `date -u` and a "started clean" note.

Also write `macOS`-side `scripts/50-preflight.sh` that re-checks host free space, VM state,
snapshot list, and shared-folder round-trip.

### Phase 7 — Close out

- `SETUP.md`: what was built, exact commands, where things live, how to roll back, what is
  emulated vs native on ARM, and every waiver/deviation from this prompt.
- `HANDOFF.md`: status, next step, open blockers, the one thing most likely to bite tomorrow.
- Final chat message: PASS/FAIL table for A1–A10, the 5-line event-day cheat sheet,
  and anything I must do by hand (H1/H2 items) — nothing else.

## 6. Category → tool mapping to sanity-check coverage

forensics → Volatility3, EZ tools, FTK, Wireshark, HxD, KAPE
rev → Ghidra, WinDbg, x64dbg, DIE, PE-bear, ImHex, `strings`
pwn → WSL Ubuntu, pwntools, gdb + pwndbg, ROPgadget, onec_gadget, mingw (for building)
crypto → pycryptodome, z3, sympy, gmpy2, CyberChef, `openssl`
web → CyberChef, Burp/Caido (optional), curl, `jq`, `ffuf` (WSL), Python `requests`
misc → 7z, ExifTool, binwalk/zsteg (WSL), ImageMagick, `qpdf`, `oletools`
AD → RSAT, BloodHound CE, SharpHound, impacket (WSL), Rubeus/mimikatz (lab only)

If a category is missing from tomorrow's rulebook, still install its P0 row — the cost is
small and the downside of a missing tool mid-event is large.

## 7. Failure handling

- Windows ARM install loops / no boot: verify ISO arch, EFI + vTPM, then retry once with a
  fresh disk. If it fails twice, stop and report — do not thrash.
- No ARM64 image obtainable: do **not** fall back to QEMU x86 emulation. Report the blocker
  with three options (evaluation image, external Windows host, Linux+WSL-only posture).
- vmcli flag mismatch: read `--help`, adapt, log the deviation in `SETUP.md`.
- Tool install fails on ARM: try x64 build under emulation, then WSL, then note as gap.
- Running out of time: cut P1/P2, finish A1–A8, and leave `HANDOFF.md` describing exactly
  what to do tomorrow morning.

## 8. Reporting style

Dry, factual, evidence-first. No motivational filler. Every claim carries the command and
the output that proves it. If something is unverified, label it `UNVERIFIED` and say what
test would settle it.

**Start now with Phase 0.** Print the preflight numbers, then either stop at H1/H3 with a
blocker card, or continue through Phase 5 without asking further questions.
