# Death Note

## Category

Reverse Engineering

## Summary

`death_note` is a stripped, statically linked Go ELF. The program checks a
30-byte name through reversible byte transforms. The obvious success branch
prints a decoy `wrong_p4g3` flag, but reversing the final target recovers the
real accepted value.

## Technique

The verifier applies six rounds over 30 bytes:

1. substitute each byte through a 256-byte table
2. apply a forward prefix sum modulo 256
3. apply a backward prefix sum modulo 256
4. rotate left by the round rotation
5. XOR each byte with the round key

Each step is reversible, so `solve.py` extracts the embedded tables, walks the
rounds backward, and verifies the recovered bytes against the original binary.

## Reproduce

```bash
python3 ReverseEnginner/Deathnote/solve.py ReverseEnginner/Deathnote/death_note
```

Output:

```text
[+] FLAG: MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}
[+] binary verification: ok
```

## Flag

```text
MPTC{4ll_4cc0rd1ng_t0_k3ik4ku}
```
