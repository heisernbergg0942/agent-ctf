# Akaza — FlagYard (Reversing, Hard)

> In this world, the strong devour the weak. Only by rising above your limitations
> can we truly become powerful.

**Category:** Reversing
**Status:** verified solved

## Summary

`Akaza.exe` is an x86-64 PE32+ console binary whose `main` lives in a custom
`.0Dev` section and is **control-flow flattened**: every basic block ends by
loading a state number into `eax` and jumping back to a 42-entry
`cmp eax, N / jne` dispatcher chain at `0x140026008`, with `push rax; pushf` /
`popf; pop rax` around each hop to preserve flags.

Stripping the dispatcher reveals a short checker. The flag is the user's own
input — 32 characters validated two at a time:

```c
scanf("%32s", buf);
int ok = 0;
for (int i = 0; i < 16; i++) {
    uint16_t exp[3476] = {0};            // memset(.., 0, 0x1b28)
    int v = (buf[2*i] << 8) | buf[2*i+1];
    for (int j = 0; j < 3476; j++)       // primes[] @ 0x140003280
        while (v % primes[j] == 0) { v /= primes[j]; exp[j]++; }
    if (memcmp(exp, TABLE + i*0x1b28, 0xd94) == 0) ok++;   // TABLE @ 0x140006080
}
if (ok == 16) { puts("Correct Flag :D"); printf("Flag: FlagY{%s}\n", buf); }
```

Each character pair is packed into a 16-bit integer, trial-divided over the
first 3476 primes, and the resulting **uint16 exponent vector** is compared
against one of 16 pre-stored 6952-byte vectors in `.data`.

The outer loop is unrolled 4 pairs per iteration (`rbp` 4→12→20→28, `rsi += 8`,
counter `r14` 4→0), and the table index is `(rbp-4)/2`, `(rbp-2)/2`, `rbp/2`,
`(rbp+2)/2` — i.e. blocks 0..15 in order.

Inverting it needs no search at all: the target value is just
`prod(primes[j] ** TABLE[i][j])`, then split into two bytes.

Two UI strings are XOR-0x44 obfuscated with a length-prefix byte
(`0x140006040` prompt, `0x140006058` fail, `0x140006068` success) — decoding
them (`Enter the flag:`, `Wrong Flag :(`, `Correct Flag :D`) confirms the branch
polarity, i.e. that `ebx` counts *matches* and `cmp ebx, 0x10` is the win check.

## Steps

1. `r2 -A -c 'afl'` — `main` at `0x140026000`, 165 blocks, in section `.0Dev`.
2. Disassemble `main` and filter out the flattening dispatcher
   (`cmp eax, N` / `jne` / `popf` / `pop rax` / `jmp 0x140026008`) to recover the
   real control flow.
3. Identify the primes table (`0x140003280`, 3476 × `uint16`, starts 2 3 5 7 11 —
   this is the big run of odd-looking byte pairs in `strings`) and the target
   table (`0x140006080`, 16 × `0x1b28`).
4. Map VAs to file offsets via the section table (`.rdata` 0x3000/0x140003000,
   `.data` 0x6000/0x140006000) and rebuild each pair's value as a prime product.

## Reproduce

```bash
python3 FLAG_YARD/Akaza/solve.py
# [*] prompt  : Enter the flag:
# [*] success : Correct Flag :D
# [+] FLAG: FlagY{fb0e698571d655911ebfefbfd08e1d43}

# confirmed against the binary itself:
echo fb0e698571d655911ebfefbfd08e1d43 | wine FLAG_YARD/Akaza/extracted/Akaza.exe
# Enter the flag:
# Correct Flag :D
# Flag: FlagY{fb0e698571d655911ebfefbfd08e1d43}
```

## Flag

```
FlagY{fb0e698571d655911ebfefbfd08e1d43}
```
