# Custodian

## Category
Pwn

## Summary
Custodian has two bugs that chain cleanly. Item names are copied into the audit string and later passed directly to `printf`, giving a format-string leak. The `finalize` path asks for a note length up to 512 bytes but reads into a much smaller stack buffer, allowing a saved return address overwrite past the canary-free local buffer in `op_finalize`.

## Steps
1. Login with the embedded password `warden-stillwater-2026`.
2. Create an item named `%p.%p.%p.%p.%p.%p.%p`.
3. Run audit and use the third leaked pointer as a libc leak. In the provided libc, the leak is at offset `0x1d1460`.
4. Mark the item for transfer.
5. Finalize the item and request 512 note bytes.
6. Overflow `op_finalize` at offset `0xb8` and return to `system("/bin/sh")` using the provided libc.
7. Read `/flag.txt` from the spawned shell.

## Reproduce
```bash
cd MetaCTF/Custodian/custodian
python3 solve.py --host kubenode.mctf.io --port 31101 --libc libc.so.6
```

## Flag
SkillBit{custod14n_fmt5tr_l34k_pl4s_b0f_p4st_c4n4ry_r0p_t0_5h3ll}
