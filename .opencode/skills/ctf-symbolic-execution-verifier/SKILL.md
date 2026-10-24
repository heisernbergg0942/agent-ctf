---
name: ctf-symbolic-execution-verifier
description: Use when a RE verifier is control-flow flattened or heavy.
---
# Symbolic Execution for Flattened/Heavy Binaries

Proven on: Bl4d3.exe (FlagYard, angr), The Matrix (VM opcodes).

## When to use
- Verifier is control-flow flattened: hundreds of small arithmetic blocks all
  update a shared value and return to one big dispatcher.
- Success/failure blocks identifiable by strings (`Correct Flag :D` / `Wrong`).

## angr recipe
```python
import angr
p = angr.Project(path, auto_load_libs=False)
state = p.factory.entry_state()
# constrain input bytes to printable + known wrapper (FlagY{, })
simgr = p.factory.simulation_manager(state)
simgr.explore(find=[SUCCESS], avoid=[FAIL1, FAIL2])
flag = simgr.found[0].posix.dumps(0)  # or evaluate argv
```
Constrain printable + framing so the model is fast and unique; call `main`
directly with symbolic `argv[1]` when stdin isn't the input channel.

## Custom VM / hidden-opcode note
For a custom machine (e.g. encrypted cartridge): filter bytecode for hidden
opcodes that read/write state-relative memory or do an indirect call — those
give arbitrary R/W + code-exec from inside the VM. A rolling XOR mask over
instruction bytes can be re-encoded once total length is known.

## Pitfall
- Prefer a symbolic printable-argv solve over guessing the flattened control
  flow; avoid the failure blocks exhaustively.
