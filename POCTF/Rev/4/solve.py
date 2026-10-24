#!/usr/bin/env python3
"""
POCTF 2026 Wave 4 - "An Invented Language" (REV-132)

Stack VM from vm.c. Opcodes:
  0x01 imm32le  push        0x04 swap        0x08 and
  0x02 drop                 0x05 add         0x09 rol8 (v8, r&7)
  0x03 dup                  0x06 sub         0x0A load  m[addr]
                            0x07 xor         0x0B store m[addr]=v
                                             0x0C putchar
                                             0x0D halt

The program never emits output: it XOR-builds the flag into its 256-byte
memory with the pattern `push a; push b; xor; push addr; store`, then halts.
Two independent recoveries are implemented and cross-checked:
  1. emulate the VM, dump m[] at halt
  2. decode the push/push/xor/store pattern statically

Usage: python3 solve.py prog.bin [vm.c]
"""
import re
import struct
import sys


def emulate(code):
    s, m, out = [], [0] * 256, bytearray()
    k = 0
    while k < len(code):
        o = code[k]
        k += 1
        if o == 0x01:
            s.append(struct.unpack("<i", code[k:k + 4])[0])
            k += 4
        elif o == 0x02:
            s.pop()
        elif o == 0x03:
            s.append(s[-1])
        elif o == 0x04:
            a, b = s.pop(), s.pop()
            s += [a, b]
        elif o == 0x05:
            b, a = s.pop(), s.pop()
            s.append((a + b) & 0xFFFFFFFF)
        elif o == 0x06:
            b, a = s.pop(), s.pop()
            s.append((a - b) & 0xFFFFFFFF)
        elif o == 0x07:
            b, a = s.pop(), s.pop()
            s.append(a ^ b)
        elif o == 0x08:
            b, a = s.pop(), s.pop()
            s.append(a & b)
        elif o == 0x09:
            r, a = s.pop() & 7, s.pop() & 0xFF
            s.append((((a << r) | (a >> (8 - r))) & 0xFF) if r else a)
        elif o == 0x0A:
            s.append(m[s.pop() & 0xFF])
        elif o == 0x0B:
            addr, v = s.pop() & 0xFF, s.pop() & 0xFF
            m[addr] = v
        elif o == 0x0C:
            out.append(s.pop() & 0xFF)
        elif o == 0x0D:
            break
        else:
            raise ValueError(f"bad opcode {o:#x} at {k-1}")
    return bytes(m), bytes(out)


def static_decode(code):
    """Match `push a; push b; xor; push addr; store` groups."""
    mem = {}
    k = 0
    while k + 17 <= len(code):
        if (code[k] == 0x01 and code[k + 5] == 0x01 and code[k + 10] == 0x07
                and code[k + 11] == 0x01 and code[k + 16] == 0x0B):
            a = struct.unpack("<i", code[k + 1:k + 5])[0]
            b = struct.unpack("<i", code[k + 6:k + 10])[0]
            addr = struct.unpack("<i", code[k + 12:k + 16])[0]
            mem[addr & 0xFF] = (a ^ b) & 0xFF
            k += 17
        else:
            k += 1
    return bytes(mem[i] for i in sorted(mem))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "prog.bin"
    code = open(path, "rb").read()
    print(f"[*] {path}: {len(code)} bytes of bytecode")
    mem, out = emulate(code)
    print(f"[*] emulation finished: {len(out)} bytes emitted, "
          f"{sum(1 for x in mem if x)} nonzero memory bytes")
    flag_emu = mem.split(b"\x00")[0]
    flag_static = static_decode(code)
    print(f"[*] static decode : {flag_static.decode('latin-1')}")
    if flag_emu != flag_static:
        print("[-] emulation and static decode disagree!")
        return 1
    m = re.search(rb"POCTF\{[^}]+\}", flag_emu)
    print(f"[+] FLAG: {(m.group(0) if m else flag_emu).decode()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
