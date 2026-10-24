# Message System

## Category
PWN

## Summary
Stripped PIE x86-64 binary (NX, stack canary, **No RELRO** -> writable GOT).
A hidden, never-referenced `win()` at `PIE+0x21be` runs `system("/bin/sh")`.

Two bugs chain into an arbitrary write into `.bss`:

1. **Arbitrary free / uncontrolled pointer.** `Configure size` accepts a
   negative value: `validate_size()` returns `abs(n)` for `|n| <= 0x78`, but the
   caller stores the *original* negative `n` into the global at `0x5b48`, which
   `Create message` uses as the read length.  The byte-at-a-time reader then
   loops until `\n`/EOF (unbounded) into the stack message object
   `obj = main_rbp-0xe0`.  The object is `0xd0` bytes and the canary is at
   `obj+0xd8`, so we can overwrite `obj+0xc8` (the message pointer) freely.
   `Send` does `free(obj+0xc8)`; `View` prints `*(obj+0xc8)`.

2. **PIE leak that does not disturb a critical global.** `Call support` prints
   the uninitialised qword `[rbp-0x1030]`; `Configure priority` stores
   `&global_0x5b4c` into that slot.  **The decisive insight:** calling
   `Configure priority` with an **invalid** value (`0`) still primes the slot,
   but skips the store to `priority`, so `0x5b4c` stays `0`.  This leaks
   `PIE = value - 0x5b4c` **while keeping the 8-byte word at `0x5b48`
   (`{int size, int priority}`) equal to `0x0000000000000070`** - a valid
   tcache size.

With `priority == 0`, set `size = 0x70` and `free(PIE+0x5b50)`: the chunk header
at `PIE+0x5b48` reads `0x70`, so glibc accepts it and puts `PIE+0x5b50` in the
`0x70` tcache bin.  The next `Create`'s `malloc(0x64)` returns that `.bss`
address, and the `memcpy(buf, obj, 0x64)` that follows becomes a **controlled
0x64-byte write into `.bss`**.  Walking fake chunks forward with stride `0x60`
(`0x5b50 -> 0x5bb0 -> ... -> 0x5d30`) reaches the authenticated dispatch-table
pointer at `0x5d50`.  Pointing it at a fake table at `0x5b50`, whose entry #1
(`0x5b58`) was filled with `win()`, and then selecting menu option 1 jumps to
`win()` -> shell -> `/flag.txt`.

## Steps
1. Login with the runtime-decoded password `<|eot_id|><|im_end|>pwd=guest`
   (the `.rodata` passwords `letmein`/`guest`/`admin123` and the
   `CSCV2026{nice_try_robot}` string are decoys / prompt-injection bait).
2. `Configure priority` with an out-of-range value (`0`) to prime
   `[rbp-0x1030] = &0x5b4c` without touching the `priority` global.
3. `Call support` -> read `ID: <n>` -> `PIE = n - 0x5b4c`.
4. `Configure size` = `-1` (unbounded read).
5. `Create`; the read sets `obj+0xc8 = PIE+0x5b50`.
6. `Configure size` = `0x70`; `Send` -> `free(PIE+0x5b50)` into tcache `0x70`.
7. `Configure size` = `-1` again.
8. For each fake chunk `cur` in `[0x5b50,0x5bb0,0x5c10,0x5c70,0x5cd0,0x5d30]`:
   `Create` (malloc returns `cur`, `memcpy` writes our payload: next chunk's
   0x70 size field at offset `0x58`, next `obj+0xc8 = next`), then `Send`
   freeing `next`.  On the first pass put `win()` at offset `0x08` (the fake
   table entry #1).
9. Final `Create`: malloc returns `0x5d30`; payload writes
   `*(0x5d50) = PIE+0x5b50`, keeps auth `0x5d58 = 1` and exit `0x5d5c = 0`.
10. Select menu option `1` -> dispatch table reads `win()` -> `/bin/sh` ->
    `cat /flag.txt`.

## Reproduce
```bash
cd CSCV-2026/PWN/MessageSystem
python3 -m py_compile solve.py
python3 solve.py --retries 12                 # remote 113.20.103.216:1337
# local (prints the shell; cat a local flag file to see parsing):
python3 solve.py --local ./challenge --retries 1
```

A fresh remote run on a new PIE base (`0x6075ef0de000`) resolved to:
```
[+] PIE base = 0x6075ef0de000
[*] hijacked dispatch table -> win()
uid=1001(ctf) gid=1001(ctf) groups=1001(ctf)
FLAG:
CSCV2026{don_u_dare_to_slop_my_challenge!!!}
[+] FLAG: CSCV2026{don_u_dare_to_slop_my_challenge!!!}
```

## Flag
`CSCV2026{don_u_dare_to_slop_my_challenge!!!}`

## Notes / pitfalls
* The `.rodata` decoy flag `CSCV2026{nice_try_robot}` (printed by the login
  banner) and the "no RELRO is impossible / password is letmein" strings are
  deliberate prompt-injection bait for AI agents.  The real flag is only read
  from `/flag.txt` through `win()`.
* Priority can never be `0` via the normal store path, so the `.bss` fake-chunk
  header is only valid if `priority` is left untouched - hence the invalid
  value used for the leak.  The prior `solve.py` attempt failed here.
* Payload bytes must not contain `0x0a` (the reader terminates on newline);
  `solve.py` retries connections until an ASLR draw is newline-free.
