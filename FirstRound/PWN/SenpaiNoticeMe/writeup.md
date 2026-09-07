# Senpai Notice Me

## Category

PWN

## Summary

Although filed under PWN, this is a static binary-reversing solve. The solver
extracts compiler-emitted verifier tables from the binary, rebuilds the
substitution and round masks, then reverses five rounds of byte transforms to
recover the accepted input.

## Reproduce

```bash
python3 PWN/SenpaiNoticeMe/solve.py PWN/SenpaiNoticeMe/senpai
```

Output:

```text
[+] FLAG: MPTC{n0t1c3d_m3_f1n4lly!!}
```

## Flag

```text
MPTC{n0t1c3d_m3_f1n4lly!!}
```
