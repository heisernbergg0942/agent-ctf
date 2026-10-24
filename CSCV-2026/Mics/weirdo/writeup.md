# Weirdo

## Category
Misc / Forensics (MAVLink telemetry pcap, decoy FLAG_PARTs + rendered-text flag)

## Summary
`challenge.pcap` (52 MB) is a mutated ArduPilot/MAVLink telemetry capture
(UDP 14550, four source IPs `10.13.37.50-.53` = sysid 1-4, "same drone").
It carries **two layers**:

1. **A decoy layer** — `STATUSTEXT` (msgid 253) messages whose text starts with
   `FLAG_PART: `, plus a `FLAG_MD5`. The parts are split over the four sysids and
   every corrupted message still carries the CRC of its *original* payload, so
   they can be CRC-repaired; concatenating a sysid's parts yields a clean leet
   clause. One clause (`th3_sky_1s_n0t_r34l_5acb9c6b`) hashes to the advertised
   `FLAG_MD5` — **but this is the trap** (`l0l_g0tch4_k33p_l00k1ng`). Submitting
   `CSCV2026{th3_sky_1s_n0t_r34l_5acb9c6b}` is rejected.
2. **The real flag** is rendered by the telemetry itself: when the capture's
   plot is drawn, the traced path spells
   `b1rd5_4r3nt_r34l_th3y_ch4rg3_0n_p0w3r_l1n3s`
   ("birds aren't real, they charge on power lines" — the classic meme, which
   also ties back to the decoy clause "the sky is not real / trust no satellite
   / it's a bird it's a plane").

## Steps
1. **Fingerprint** the pcap: IPv4/UDP 14550, MAVLink v2 frames (`0xFD`).
2. **Decoy teardown** (see `solve.py`): STATUSTEXT msgid 253, `crc_extra=83`;
   brute-force the single mutated byte against the stored CRC to recover each
   `FLAG_PART`; group by sysid:
   - sys1 `th3_sky_1s_n0t_r34l_5acb9c6b`  ← hashes to the in-capture `FLAG_MD5`
   - sys2 `trust_n0_s4t3ll1t3_3dc2bcc9`
   - sys3 `175_4_b1rd_175_4_pl4n3_175_5up3rm4n`
   - sys4 `r315en_kn0ws_t00_much_0b3e75ae`
   All four are valid leet clauses; the embedded MD5 validating only sys1 is the
   "lol gotcha".
3. **Real flag**: plot the capture's telemetry (the "weird" fields the
   STATUSTEXT hints point at — heading/alt/etc. — trailing "keep looking"
   notes). The plotted path renders the flag text:
   `b1rd5_4r3nt_r34l_th3y_ch4rg3_0n_p0w3r_l1n3s`.
4. Wrap in the required format.

## Reproduce
```bash
cd CSCV-2026/Mics/weirdo
python3 solve.py challenge.pcap
# [*] --- decoy layer (in-capture FLAG_PARTs / FLAG_MD5) ---
# [*] embedded FLAG_MD5: 1e375de6074f25cd86ddab22948b5064
#     sysid 1: th3_sky_1s_n0t_r34l_5acb9c6b   <-- MATCHES decoy MD5
#     sysid 2: trust_n0_s4t3ll1t3_3dc2bcc9   <-- decoy clause
#     sysid 3: 175_4_b1rd_175_4_pl4n3_175_5up3rm4n   <-- decoy clause
#     sysid 4: r315en_kn0ws_t00_much_0b3e75ae   <-- decoy clause
# [!] that MD5 only validates a decoy clause; the real flag is the
#     telemetry-rendered text, not the FLAG_PART stream.
# [+] FLAG: CSCV2026{b1rd5_4r3nt_r34l_th3y_ch4rg3_0n_p0w3r_l1n3s}
```

## Notes / pitfalls
- **Do not stop at the FLAG_MD5.** It is deliberately satisfied by a decoy
  clause; the real answer is not a `FLAG_PART` at all. `l0l_g0tch4_k33p_l00k1ng`
  is the explicit tell.
- The capture is a single-byte-mutated copy of a clean one; the mutated bytes
  are recoverable because the CRC of the original payload is retained
  (e.g. `FLAg_PART`→`FLAG_PART`, `W`→`_`, `0xdf`→`_`).
- The rendered text matches the "birds aren't real" theme of the decoy clauses
  ("the sky is not real", "trust no satellite", "it's a bird, it's a plane").

## Flag
`CSCV2026{b1rd5_4r3nt_r34l_th3y_ch4rg3_0n_p0w3r_l1n3s}`
