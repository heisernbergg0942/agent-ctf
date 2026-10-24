# PhoneBook — "The force of memory"

## Category
PWN (FlagYard) — `tcp.flagyard.com:30760`

## Flag
```
FlagY{3efdd7aeff2b8137504b24fcf8702c2f}
```

## Summary
glibc 2.27 heap challenge. Two bugs:
1. `read(0, numbers[i]+8, malloc_usable_size(numbers[i]))` — writes exactly 8 bytes past the user area, landing on the NEXT chunk's size field → overwrite `top->size = -1` → **House of Force** (the title's "FORCE").
2. `free(numbers[i])` never NULLs the slot (UAF) + signed index check allows negatives — decoys; tcache double-free is patched in this libc, but the corrupted-top-size check is NOT.

Constraint: main's loop runs exactly 8 times (`mov [rbp-0x1c],8`) — the whole chain must fit in 8 operations.

## Steps (8-op chain)
1. `add(0x500)` — leak chunk A (too big for tcache → unsorted bin when freed)
2. `add(0x18)` — guard G adjacent to top; its read() overflow sets `top->size = 0xffffffffffffffff`
3. `del(0)` — A → unsorted bin (G stops consolidation into top)
4. `view(0)` — `number: %ld` leaks unsorted head (main_arena+0x60) → libc base
5. `add(-0x788)` — House of Force: nb wraps to -0x780, top moves back to heap base
6. `add(0x600)` — returns the tcache_perthread_struct; forge `entries[8] = __free_hook`, `counts[0..7] = "/bin/sh\0"`
7. `add(0x90)` — tcache idx 8 returns `&__free_hook`; scanf writes `system`
8. `del(2)` — free(tcache struct whose first 8 bytes are "/bin/sh") → `system("/bin/sh")`

## Reproduce
```bash
python3 solve_phonebook.py          # remote
python3 solve_phonebook.py local    # local
```

## Key Lessons
- **Challenge titles are hints**: "The force of memory" = House of Force
- **malloc_usable_size off-by-one**: `read(mem+8, usable_size)` overflows exactly 8 bytes onto next chunk's size
- **glibc 2.27-3ubuntu1.6**: has tcache double-free check, lacks corrupted-top-size check → HoF viable
- **Operation budget**: count loop iterations before designing the chain
- **Negative malloc sizes**: signed size check + scanf %ld = House of Force distance trick, heap-base independent
