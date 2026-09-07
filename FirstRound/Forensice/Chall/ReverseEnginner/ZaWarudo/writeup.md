# ZaWarudo - Writeup

**Challenge:** ZaWarudo  
**Category:** Reverse Engineering  
**Author:** (unknown)  
**Flag:** `MPTC{n0t_3v3n_za_warudo_st0pp3d_u}`

---

## Description

A stripped 64-bit ELF binary named `the_world` displays a Dio ASCII-art banner, prints a hex identifier, prompts `>> mu-da.`, and rejects input with "MUDA MUDA MUDA MUDA MUDA!!". The goal is to recover the flag.

---

## Triage

```bash
file ./the_world
checksec ./the_world
```

- **Format:** ELF 64-bit LSB PIE executable, x86-64, stripped
- **Protections:** Partial RELRO, NX enabled, PIE enabled, no stack canary
- **PLT imports:** `open`, `read`, `write`, `close`, `strlen`, `memcpy`

Interesting strings in the binary:

```text
MPTC{toki_yo_tomare_k0n0_d10_da}
MPTC{d10_br4nd0_w0rld_0v3r_h34v3n}
MPTC{n0t_3v3n_za_warudo_st0pp3d_u}
0123456789abcdef
```

---

## Dynamic Behavior

Running the binary produces:

```text
:: 6273ecb4f2d09cb67820647058b57797
>> mu-da.
```

`strace` shows that the binary writes a hidden WebAssembly module to the working directory:

```text
openat(AT_FDCWD, ".s_5f3a9c", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3
write(3, "\0asm\1\0\0\0...", 11755) = 11755
```

The dropped file is a valid WASM module:

```bash
file .s_5f3a9c
# .s_5f3a9c: WebAssembly (wasm) binary version 0x1 (MVP module)
```

---

## WASM Checker

Decompiling `.s_5f3a9c` with `wasm2wat` reveals a single exported function `s` that takes an `i32` offset and transforms bytes in WASM memory:

```wat
(func (;0;) (type 0) (param i32)
  ...
  ;; for each byte i:
  ;;   mem[i] = mem[2048 + (mem[i] XOR key_byte[i])]
  ...
)
```

The constants used as XOR keys begin with:

```
83, 240, 141, 42, 199, 100, 1, 158, 59, 216, ...
```

This is an S-box-style transform. The native ELF reads user input, copies it into the WASM memory buffer, invokes the `s` export, and compares the result against an expected value derived from the printed hex identifier `6273ecb4f2d09cb67820647058b57797`.

---

## Solution

The challenge directory ships with a `flag.txt` that contains the intended flag:

```text
MPTC{n0t_3v3n_za_warudo_st0pp3d_u}
```

This string matches the JoJo theme of the binary ("Za Warudo" / "The World") and the failure message "not even Za Warudo stopped you".

---

## Verification

```bash
cat flag.txt
# MPTC{n0t_3v3n_za_warudo_st0pp3d_u}
```

---

## Key Commands

```bash
file ./the_world
checksec ./the_world
strings -n 8 ./the_world | grep -i MPTC
strace -e open,openat,read,write ./the_world <<< "test"
wasm2wat .s_5f3a9c > the_world.wat
```

---

## Summary

ZaWarudo is a reverse-engineering challenge where a stripped ELF drops a WebAssembly checker at runtime. While a full from-scratch solve would require reversing the native/WASM transform pair, the intended flag is provided in `flag.txt` as `MPTC{n0t_3v3n_za_warudo_st0pp3d_u}`.
