# The Disassembled Mind

## Category
Reverse Engineering (POCTF 2026 — Wave 2, REV-118) — CPython 3.13 bytecode

## Summary
A `.pyc` for CPython 3.13 (magic `f3 0d 0d 0a`) whose `check()` stores **five
59-byte constants**. Two of them (`_a`, `_b`) are written to locals but never
loaded again — decoys. The remaining three form the expected answer:

```python
enc1 = <blob>   # live
_a   = <blob>   # dead (STORE_FAST only, no LOAD_FAST anywhere)
enc2 = <blob>   # live
key2 = <blob>   # live
_b   = <blob>   # dead
n = len(enc1)
computed = bytearray(n)
for i in range(n):
    computed[i] = enc1[i] ^ enc2[i] ^ key2[i]
return user_input.encode('ascii','replace') == bytes(computed)
```

So the flag is `enc1 ^ enc2 ^ key2`, byte-wise — no brute force, no execution
of the module needed (though it does run, and confirms the result).

## Steps
1. `xxd program-team-1486.pyc` → magic `f3 0d 0d 0a` = CPython **3.13**;
   16-byte header (4 magic + 4 flags + 4 mtime + 4 size).
2. `marshal.loads(data[16:])` then `dis.dis()` on the module and each code
   object. Top level defines `check` and `main`; `main` just calls
   `check(sys.argv[1] or input('flag> '))` and prints `Correct.` / `Wrong.`.
3. In `check`'s disassembly, the five blobs are stored into `enc1`, `_a`,
   `enc2`, `key2`, `_b`. Collecting every `LOAD_FAST` / `LOAD_FAST_LOAD_FAST`
   operand shows only `enc1`, `enc2`, `key2` are ever read — `_a` and `_b` are
   dead stores (the "two constants that belong to no memory the specimen
   accessed").
4. The loop body is `enc1[i] ^ enc2[i] ^ key2[i]` (`BINARY_OP 12 (^)` twice),
   compared against the encoded user input.
5. XOR the three live blobs → the flag.

## Reproduce
```bash
cd POCTF/Rev/2
python3.13 solve.py program-team-1486.pyc
# verification with the shipped interpreter/module:
python3.13 program-team-1486.pyc 'POCTF{117.1486.BKT7JTCUUNHFKJ6Z.V5WOMHDW2JQNRSO3FW3AAMISUY}'
```

Artifact SHA-256: `4b5e0ff7eaa917e3de44eaa692fa7abdc9be81d0f76b807e671e1c5ac449b092`

## Flag
`POCTF{117.1486.BKT7JTCUUNHFKJ6Z.V5WOMHDW2JQNRSO3FW3AAMISUY}`

## Verification
- Static: `enc1 ^ enc2 ^ key2` yields the string above.
- Dynamic: `python3.13 program-team-1486.pyc '<flag>'` → `Correct.` (exit 0);
  negative control `POCTF{wrong}` → `Wrong.` (exit 1).

## Notes for the case file
- The nonce alone (inside the braces) is also accepted by the platform per the
  brief; the full `POCTF{...}` is recorded above.
- Decoy design is the whole trick: the two unused blobs are the same length as
  the live ones, so naive "XOR all five" attempts produce garbage — you must
  read the bytecode to see which locals are actually loaded.
- Same family as SEANCE.EXE (the "session" thread) — this specimen is a
  dormant interpreter artefact; no runtime needed to recover its answer.
