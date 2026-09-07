# Claw

## Category

PWN

## Summary

The remote service reads a move into a stack buffer and echoes it as a C string.
By sending longer input, adjacent stack bytes leak; at offset 72 the saved control
data can be overwritten. Returning to `0x401a33` reaches the real jackpot
routine. The nearby routine at `0x4019e4` prints a decoy flag and explicitly
rejects it with `No. Not that one. Skill issue.`

## Technique

1. Connect to the service and observe the single input prompt.
2. Send varying input lengths and notice non-input bytes printed after the move.
3. Use the leak to identify static code pointers, then overwrite the return
   address with the hidden win routine.
4. Payload:

```text
"A" * 72 + p64(0x401a33)
```

## Usage

```bash
python3 PWN/Claw/solve.py
```

## Flag

```text
MPTC{th3_cl4w_w4s_r1gg3d_4ll_4l0ng_gg}
```
