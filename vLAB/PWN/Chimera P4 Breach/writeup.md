# Chimera P4: Breach (PWN — Extreme)

## Summary
CHIMERA core control node — text protocol server (`set`/`status`/`transmit`/`quit`). PIE + canary + NX. Format-string leak via unsanitized `printf(callsign)` in `status`, then stack overflow in `transmit` → ret2win.

## Steps
1. **Recon**: `breach` listens on `:1339`. SSH to host to grab binary — identical to local copy (`md5 96b86dda7780438cd60d7d08891a5879`).
2. **Format-string leak**: `set` reads into `.bss:callsign` without sanitizing `%N$p`. `status` does `printf("%s", callsign)` → leaks 18+ stack slots. idx 7 = canary (low byte 0x00), idx 9 = saved ret addr into main (offset 0x171a → PIE base).
3. **Stack overflow**: `transmit` reads attacker-length (clamped 0..0x190) then `read(0, rbp-0x50, len)` — overwrites canary, saved rbp, return addr.
4. **Exploit**: ret2win via `win()` (PIE+0x12c9) which `fopen`s `/flag.txt` and `printf`s it.
5. **Stack alignment fix**: direct `ret → win()` crashes because RSP needs 8 mod 16 at function entry. Insert `ret` gadget (PIE+0x101a) as trampoline: `pad[0x48] + canary + fake_rbp + ret_gadget + win_addr`.
6. **Flag**: `vLAB{pwn-extreme-breach_b6a1716eaebc}` — verified correct by portal.

## Reproduce
```bash
python3 exploit.py  # from this directory
```

## Flag
vLAB{pwn-extreme-breach_b6a1716eaebc}
