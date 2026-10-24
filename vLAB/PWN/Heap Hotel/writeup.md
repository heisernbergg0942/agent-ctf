# Heap Hotel

## Category
Pwn

## Summary
`hotel` booking service on `:1339` (glibc 2.36). Each room struct holds an indirect call pointer
`room.print_fn` at offset `0x48`. `delete_booking` frees a room without NULLing the pointer
(use-after-free) and `edit_booking` writes `0x80` bytes into a smaller allocation (heap overflow).
Combining both gives tcache fd-poisoning and an arbitrary indirect call.

## Steps
1. Allocate bookings and leak a heap pointer to defeat glibc 2.36 `PROTECT_PTR` fd mangling
   (tcache `fd` is XORed with `addr >> 12`, so the chunk address is required).
2. Free a room into tcache, then abuse the UAF/overflow to overwrite its mangled `fd` with the
   target address (mangled with the leaked heap base).
3. Two further allocations walk the poisoned list and return a pointer overlapping the live room
   struct's `print_fn` field.
4. Overwrite `print_fn` with `win`, then call `view` — the indirect call lands in `win()`, which
   prints the flag and drops to `system("/bin/sh")`.

## Reproduce
```bash
python3 vLAB/PWN/Heap Hotel/solve.py
```

## Flag
vLAB{h34p_h0t3l_ch3ck0ut}
