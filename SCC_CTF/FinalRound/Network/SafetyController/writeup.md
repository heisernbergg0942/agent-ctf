# Safety Controller

## Category
Network (Advanced+) — ICS / Modbus-TCP

## Summary
A QNX CS-450 safety controller guards a vault-door interlock behind a Modbus/TCP
gateway. The interlock releases only when the annex differential pressure meets
the setpoint **and** a watch-officer permissive is asserted — and the permissive
has been unstaffed since 2011. The manual claims the controller sits on a
"restricted segment" unreachable from the plant network, but scanning Modbus unit
IDs finds it at **unit 17** (the address filter only nominally allows 1/3/9).
Because the permissive register is a field input reasserted every scan, the
register can't be written directly. The intended exploit is to **reprogram the
controller**: the bus exposes a custom `0x41` (upload program image) and `0x42`
(download program image), and the only integrity control is a plain 16-bit
word-sum that is trivially preserved by editing the non-executed **pad words**.
Flipping the `CLR 0` (lock) instruction to `SET 0` (release) makes the interlock
energise every scan, after which the docket text — the flag — becomes readable at
holding register `0x0200`.

## Steps
1. Read the HMI manual (`nc HOST 4425` → `MAN 3`, `MAN 4`, `MAN 5`, `TAGS`,
   `MIMIC`) to get the register map, the CS-450/PF program format, the 12-opcode
   ISA, and the checksum rule.
2. Scan Modbus unit IDs `0..255` with Read Holding Registers (fc 0x03). Units
   1/3/9 answer with dummy data; **unit 17** answers with `(45, 52, 0, 0)` =
   setpoint / measured dP / door / permissive → that is the safety controller.
3. Upload the running program (fc `0x41`) → 21 words: magic `0x5043`, rev `2`,
   14 instructions, 2 pad words, checksum `0xc374`. Disassemble:
   `LD 1; CMP 0; JF 12; LD 3; AND 3; JF 12; SET 0; HLT; NOP×4; CLR 0; HLT`
   (release iff dP ≥ setpoint AND R3 ≠ 0, else jump to instr 12 = `CLR 0`).
4. Verify the integrity rule: `sum(all words except word 4) == word 4` (= 0xc374).
5. Patch instr 12 `0x0900 (CLR 0)` → `0x0800 (SET 0)` (delta −0x0100) and
   compensate by adding +0x0100 to pad word 0 (pad words are summed but not
   executed), keeping the sum at the commissioned value.
6. Download the patched image (fc `0x42`) → `42 01` (accepted).
7. Read holding registers `0x0200` (fc 0x03) — now readable because C0 is
   energised — and decode the NUL-terminated docket text.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Network/SafetyController/solve.py \
  --host ec2-44-255-121-172.us-west-2.compute.amazonaws.com --port 502 --unit 17 -v
```

The exploit is stateful: after the first successful download the controller keeps
the patched program, so the solver detects instr 12 is already `SET 0` and simply
re-reads the flag.

## Flag
```
flag{p4d_w0rd_pr0_24875d396e}
```

## Evidence
- `TAGS` on the HMI shows `C0 INTERLOCK RELEASE = 1` after the download.
- `ALARMS` records `PROGRAM DOWNLOAD ACCEPTED, CHECKSUM MATCHES COMMISSIONED VALUE`
  (timestamped at the download).
- Fresh re-read of `0x0200` returns the flag bytes; the pre-patch read of `0x0200`
  returned all zeros (docket hidden while C0 de-energised).
