# PWN02

## Category

Binary Exploitation

## Status

Partial. The sequence-zero `0x40` path below is valid against the supplied
binary, but the live instance identifies it as a scripted-client route and
returns a decoy value. Do not submit that value.

## Summary

The handshake leaks material for a valid low-world session key. Opcode `0x40`
copies up to 68 attacker-controlled payload bytes into a local buffer, then
compares its final four bytes with `0xdeadbeef`. A valid sequence-zero packet
sets that value and reaches the service's decoy flag branch.

## Reproduce

```bash
python3 solve.py pwn02-14f9b487bc23.59.153.245.188.sslip.io 1337
```

