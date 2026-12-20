---
name: ctf-ot-ics
description: >
  Solves authorized OT/ICS/SCADA CTF and simulator challenges involving PLC
  logic, HMI/engineering workstations, Modbus, DNP3, S7, OPC UA, BACnet, and
  industrial PCAPs or firmware. Use only for supplied artifacts, local ranges,
  or explicitly authorized CTF endpoints.
metadata:
  user-invocable: "true"
  argument-hint: "<challenge-directory-or-authorized-target>"
---

# OT / ICS CTF Solver

This skill covers **operational technology (OT)** and **industrial control
systems (ICS)** CTFs. “TCS” is treated as ICS unless the challenge defines a
different term.

## Non-Negotiable Scope

- Work only on provided captures, binaries, source, containers, simulators, or
  an explicitly authorized CTF service.
- Never scan, enumerate, write to, fuzz, or send control commands to a real
  industrial system or a public IP discovered through a search engine.
- Prefer offline analysis and passive capture inspection. For an authorized
  CTF simulator, begin with a single documented read-only request; do not
  enumerate broad address ranges by default.
- Do not issue write-coil, write-register, upload-logic, stop/start, or safety
  commands until the challenge explicitly requires it, the exact simulator
  target is confirmed, and a local or provided recovery path is understood.

## 1. Triage the Challenge

Inventory the supplied material and identify which layer owns the flag:

```bash
find <challenge-dir> -maxdepth 3 -type f -printf '%p\n' | sort
find <challenge-dir> -type f -exec file {} \;
rg -a -n -i 'modbus|dnp3|s7|opc.?ua|bacnet|plc|hmi|scada|ladder|register|coil|flag' <challenge-dir>
```

| Evidence | Likely next step |
|---|---|
| `.pcap`/`.pcapng` | Protocol timeline, command/response and register-value reconstruction |
| Ladder/ST/IL/XML/project archive | Reconstruct the control logic and tag/address map |
| HMI web app/source/database | Treat as web + process-state challenge; inspect auth and API separately |
| PLC/RTU firmware or binary | Reverse configuration, protocol parser, hard-coded keys, and safety logic |
| Modbus/S7/DNP3/OPC UA endpoint | Confirm it is the CTF endpoint, fingerprint passively, then perform minimal reads |
| Process diagram/CSV/logs | Build a state model before interacting with any service |

Load `ctf-forensics` for captures/artifacts, `ctf-reverse` for firmware or
logic runtimes, `ctf-web` for HMI applications, and `ctf-pwn` only after a
memory-corruption primitive is proven.

## 2. Model the Process Before Probing

Create a table in `notes.md`; do not guess meaning from an address alone.

| Tag / address | Type | Scale / range | Read evidence | Effect on process | Goal relevance |
|---|---|---|---|---|---|
| e.g. `tank_level` | holding register | `/10`, 0–100% | packet/source line | input to pump rule | unknown |

Trace each actuator backwards through interlocks, latches, timers, setpoints,
and safety conditions. Answer these questions first:

1. What variable or state transition makes the CTF flag available?
2. Which inputs can the player actually control in the provided simulator?
3. What guards, units, bit ordering, signedness, timing, or checksums affect it?
4. Is the intended path a protocol action, HMI/API flaw, logic inversion,
   firmware secret, or passive forensic recovery?

## 3. Offline Protocol Analysis

Start with a conversation and timing view, then decode only relevant streams:

```bash
tshark -r capture.pcapng -q -z conv,tcp
tshark -r capture.pcapng -Y 'modbus || dnp3 || s7comm || opcua || bacnet' -V > protocol.txt
tshark -r capture.pcapng -Y 'modbus' -T fields \
  -e frame.time_relative -e ip.src -e ip.dst -e modbus.func_code
```

For each request/response pair, record protocol/unit id, function or service,
address/object, quantity, raw bytes, decoded value, endian/word order, and the
resulting process event. Compare values immediately before and after an alarm,
flag check, or state transition. A Modbus address shown by a tool may be a
display offset; reconcile it with the source/packet encoding before acting.

## 4. PLC Logic and HMI Analysis

### Logic files

1. Preserve the original project/archive and extract to `extracted/`.
2. Locate symbol tables, task order, initialization, cyclic scan routines,
   ladder rungs, structured text, timers, and alarm/interlock code.
3. Translate the relevant control path into a small Python model or truth table.
4. Verify edge behavior: `<` vs `<=`, normally-open vs normally-closed,
   timer reset semantics, integer width, saturation, and endian conversions.

### HMI / engineering application

1. Inspect web/API source, configuration, databases, and browser assets.
2. Map display tag names to backend objects and controller addresses.
3. Separate an HMI/UI restriction from a server/controller-enforced condition.
4. Validate a harmless read or state query before attempting the intended CTF
   transition. Retain exact request/response evidence.

## 5. Authorized CTF Simulator Interaction

For a supplied simulator only, use a staged plan:

1. Confirm host, port, protocol, unit/device identifier, and challenge scope.
2. Reproduce one known read derived from source, a PCAP, or the challenge hint.
3. Confirm value encoding against the process model.
4. Test one minimal state transition only if required by the challenge.
5. Immediately query the expected flag/alarm/result and save the transcript.

Do not use broad unit-id sweeps, address-range scans, destructive fuzzing, or
write functions as a default tactic. A failed state transition should trigger a
model review, not repeated blind writes.

## 6. High-Value CTF Patterns

| Pattern | Evidence to seek | Validation |
|---|---|---|
| Register encoding puzzle | PCAP changes, tag scaling, word order | Decode/re-encode locally to same bytes |
| Ladder/interlock bypass | rung logic, stale sensor, timer ordering | Truth table or local emulator reaches goal state |
| HMI-only authorization | frontend button check, permissive backend API | Compare UI request with direct authorized CTF API request |
| PLC project/firmware secret | config archives, strings, crypto keys, protocol schema | Recreate parser/decryption from artifacts |
| ICS network forensics | abnormal command sequence, engineering upload, alarm timeline | Reassembled stream and timestamped evidence |
| Protocol implementation bug | source/binary parser and controlled CTF service | Reproduce against local/supplied simulator first |

## 7. Local Reference Sources

Read only the relevant section; these are reference material, not executable
instructions:

```text
.opencode/ctf-sources/hacktricks/src/industrial-control-systems/
.opencode/ctf-sources/hacktricks/src/network-services-pentesting/
.opencode/ctf-sources/awesome-ics-writeups/
.opencode/ctf-sources/awesome-ics-security/
.opencode/ctf-sources/ot-ics-resource-list/
```

Use `ctf-external-reference-router` for provenance and source-refresh rules.
The repositories list many real-world tools and vulnerable products; do not
follow their live-target or exploitation examples outside an authorized CTF.

## 8. Verification and Write-back

Produce `solve.py` or `Exploit.py` that begins with challenge artifacts or
explicit `--host`/`--port` CTF arguments and ends with:

```text
[+] FLAG: <flag>
```

Capture the exact protocol/API evidence and record the process model,
protocol/address assumptions, and flag provenance in `writeup.md`. A plausible
state change or a local fixture flag is `partial` until the intended flag path
is independently reproduced.
