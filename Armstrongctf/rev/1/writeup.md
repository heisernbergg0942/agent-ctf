# Bastion Sentinel

## Category
Reverse Engineering — finite-state validator

## Summary
The stripped PIE binary enforces the `AUTH-XXXX-XXXX-XXXX` activation format with an 8-state, 256-transition deterministic finite automaton in `.rodata`. Walking this table while constraining static characters and digit positions identifies the sole path ending at accepted state 7. The binary then decrypts and prints its payload for that key.

## Steps
1. Use the triage note to constrain the 19 input positions to `AUTH-`, decimal digits, and separators at offsets 9 and 14.
2. Extract the 8×256 DFA from offset `0x3260` and start at state zero.
3. For each allowed character position, retain valid transitions (excluding `0xff`) and track parents for every reached state.
4. Backtrack from the required final state 7 to recover `AUTH-7731-9842-8819`.
5. Run an unmodified temporary copy of the supplied ELF with that key; it decrypts and prints the operational payload.

## Reproduce
```bash
cd Armstrongctf/rev/1
python3 solve.py
```

## Flag
AJCCBC{b4st10n_st4t3_m4ch1n3-4d0fbd3cb08e31d445f5f3a8fa8ba8fb}
