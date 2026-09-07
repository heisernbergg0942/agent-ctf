# Bl4d3

## Category
Reversing — Insane (Flagyard)

## Summary

`Bl4d3.exe` is a 64-bit Windows PE compiled with MSVC. It accepts exactly one
39-byte command-line argument. Its verifier is control-flow flattened: hundreds
of small arithmetic blocks update a shared value, then return to a large
dispatcher at `0x140002450`. The path eventually checks several mixed arithmetic
constraints over the input bytes. Symbolic execution avoids reconstructing the
flattened source manually and directly solves those constraints.

## Steps

1. Extract `Bl4d3.exe` from the unencrypted ZIP and inspect it with `file`,
   `strings`, `rabin2`, and `objdump`.
2. Locate `main` at `0x140001000`. It rejects inputs whose length is not `0x27`
   (39 bytes).
3. Locate the terminal blocks:
   - success: `0x140004cea`, which prints `Correct Flag :D`;
   - failure: `0x140004cfa`, which prints `Wrong flag :(`;
   - invalid length: `0x140001030`.
4. The success block also directly checks the framing `FlagY{...}` and the final
   `}` byte.
5. In angr, call `main(2, argv)` directly, store 39 symbolic printable bytes as
   `argv[1]`, and constrain the known framing.
6. Explore toward the success block while avoiding both failure blocks. The
   resulting model yields the accepted argument.
7. Verify the result with Wine; the original binary prints `Correct Flag :D`.

## Reproduce

Install angr in a virtual environment if necessary, then run:

```bash
python3 -m venv /tmp/bl4d3-venv
/tmp/bl4d3-venv/bin/pip install angr
/tmp/bl4d3-venv/bin/python \
  BlackHATCTF/ReveseEngineer/solve.py \
  BlackHATCTF/ReveseEngineer/extracted/Bl4d3.exe
```

Direct binary verification on Linux with Wine:

```bash
WINEDEBUG=-all wine \
  BlackHATCTF/ReveseEngineer/extracted/Bl4d3.exe \
  'FlagY{d89b2c0a6d7bfcaabfd66b2b8b1d252d}'
```

Expected output:

```text
Correct Flag :D
```

## Flag

`FlagY{d89b2c0a6d7bfcaabfd66b2b8b1d252d}`
