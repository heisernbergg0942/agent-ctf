# Never Gonna

## Category

Reverse Engineering

## Summary

`never_gonna` is a stripped 64-bit ELF built with PyInstaller. The embedded
Python script asks for a password and prints it as the flag if the checker
passes.

## Technique

The PyInstaller archive contains a main script named `never_gonna`. After
extracting it and rebuilding a Python 3.11 `.pyc` header, the bytecode shows:

```python
SEED = b"never_gonna_give_you_up"
ENCODED = "S8Nny9a0FG5R9kr2BfGi14VnrXJVCkyk4MVJYBw="
ROLL = 75
```

The checker base64-decodes `ENCODED`, transforms the candidate, and compares the
result. The transform is:

```python
out[i] = raw[i] ^ sha256(SEED).digest()[i % 32] ^ prev
prev = out[i]
```

So the inverse is:

```python
raw[i] = out[i] ^ sha256(SEED).digest()[i % 32] ^ prev
prev = out[i]
```

## Commands

```bash
file ReverseEnginner/NerverGonna/never_gonna
strings -a ReverseEnginner/NerverGonna/never_gonna | grep -i pyinstaller
python3 ReverseEnginner/NerverGonna/solve.py
printf 'MPTC{n3v3r_g0nn4_g1v3_y0u_up}\n' | ReverseEnginner/NerverGonna/never_gonna
```

## Flag

```text
MPTC{n3v3r_g0nn4_g1v3_y0u_up}
```
