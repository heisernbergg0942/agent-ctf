# PressF

## Category

PWN

## Summary

The service leaks 16 bytes from its random state before command handling. Those
bytes seed a custom ARX hash that builds the command-byte permutation and the
XOR stream for encrypted payloads. Rebuilding the same state locally lets the
solver send valid encrypted commands and reach the flag path.

## Reproduce

The remote target from the challenge notes was:

```bash
nc 47.128.14.16 1342
```

Use the exploit helpers to derive the session state from the leak:

```bash
python3 PWN/PressF/exploit_auto.py 47.128.14.16:1342
```

The verified recovered flag is stored in `flag.txt`.

## Flag

```text
MPTC{n0th1ng_3v3r_g03s_wr0ng_unt1l_1t_d035_F}
```
