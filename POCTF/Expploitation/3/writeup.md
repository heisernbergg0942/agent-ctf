# Thirty-Two Steps Down

## Category

Exploitation

## Summary

`CALL` correctly permits the VM to reach its advertised user ceiling of level
32. `READ_HOST_FLAG`, however, treats that ceiling as privileged: its runtime
comparison accepts `level >= MAX_CALL_DEPTH` (32), even though the manual says
kernel level is 33. A 32-deep call chain therefore reaches the flag reader.

## Steps

1. Inspect `Sandbox.op_CALL`: the final allowed call changes the level from 31
   to 32; a call at 32 is rejected.
2. Inspect `Sandbox.op_READ_HOST_FLAG`: it only rejects levels below 32.
3. Assemble 32 nested routines, put `READ_HOST_FLAG` in the last one, then
   return through the chain.

## Reproduce

```bash
python3 solve.py --emit
POCTF_DEV_MODE=1 python3 service.py < <(python3 solve.py --emit)
python3 solve.py --remote '<fresh EXP2 token>'
```

## Flag

POCTF{129.1486.ZJUOLN7QI7IV55PO.RYPBEO5GNMNO7U5FMFZKE2J6EX}
