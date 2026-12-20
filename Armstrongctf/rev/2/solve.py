#!/usr/bin/env python3
"""Disassemble SpectreVM firmware, invert its Feistel check and decode the payload.

The runner (``spectre_runner``) is a small stack-less VM: 8 int32 registers, one
comparison flag, fixed 8-byte instructions.  This script re-implements the
instruction decoding needed to read ``firmware.spc`` structurally, then:

  1. reads the 8 per-round XOR constants and the multiplication constant,
  2. reads the accepted (r0, r1) pair from the two trailing CMP instructions,
  3. inverts the Feistel rounds to obtain the required 8-byte activation token,
  4. replays the payload decryption and prints the flag.

The recovered token is also replayed against an unmodified temporary copy of the
supplied runner as an end-to-end check.
"""

import argparse
import re
import stat
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

MASK = 0xFFFFFFFF
FLAG_RE = re.compile(rb"AJCCBC\{[^}]+\}")

# Opcodes observed in the VM dispatch table (sub_1500).
OPS = {
    0x07: "HALT",
    0x13: "NOP",
    0x2E: "MUL",
    0x37: "MOVI",
    0x4B: "XOR",
    0x5A: "MOV",
    0x6D: "ROL",
    0x7E: "ADD",
    0x81: "ROR",
    0x92: "SUB",
    0xA4: "JMP",
    0xB9: "JNZ",
    0xCC: "JZ",
    0xD8: "CMP",
    0xE5: "IN",
    0xF2: "OUT",
}


def rol(value: int, count: int) -> int:
    count &= 31
    return ((value << count) | (value >> (32 - count))) & MASK


def parse_firmware(data: bytes) -> list[tuple[int, int, int, int, int]]:
    """Return (opcode, reg_a, reg_b, reg_c, imm32) per instruction."""
    if data[:4] != b"SPC\x01":
        raise ValueError("bad firmware magic")
    version = struct.unpack_from("<H", data, 4)[0]
    count = struct.unpack_from("<H", data, 6)[0]
    if len(data) != 16 + count * 8:
        raise ValueError(f"firmware size mismatch for {count} instructions")
    if version != 1:
        raise ValueError(f"unexpected firmware version {version}")

    program = []
    for index in range(count):
        opcode, a, b, c, imm = struct.unpack_from("<BBBBI", data, 16 + index * 8)
        program.append((opcode, a, b, c, struct.unpack("<i", struct.pack("<I", imm))[0]))
    return program


def extract(program) -> tuple[list[int], int, int, int, list[int], list[int]]:
    """Pull out the Feistel constants, expected state and payload tables."""
    names = [OPS.get(op, "?") for op, *_ in program]

    def at(index):
        return program[index]

    rounds: list[int] = []
    mul_const = None
    targets: dict[int, int] = {}
    payload_keys: list[int] = []
    payload_data: list[int] = []
    base_xor = None

    index = 0
    while index < len(program) - 9:
        op, a, b, c, imm = at(index)
        # Round pattern: MOV r2,r1 / MOVI r5,K / XOR r2,r5 / MUL r2,M
        #                MOV r5,r1 / ROL r5,13 / XOR r2,r5 / XOR r2,r0
        #                MOV r0,r1 / MOV r1,r2
        if (
            names[index] == "MOV"
            and at(index)[1:4] == (2, 1, 0)
            and names[index + 1] == "MOVI"
            and at(index + 1)[1] == 5
            and names[index + 2] == "XOR"
            and at(index + 2)[1:4] == (2, 5, 0)
            and names[index + 3] == "MUL"
            and at(index + 3)[1] == 2
            and names[index + 4] == "MOV"
            and at(index + 4)[1:4] == (5, 1, 0)
            and names[index + 5] == "ROL"
            and at(index + 5)[1] == 5
            and at(index + 5)[4] == 13
            and names[index + 6] == "XOR"
            and at(index + 6)[1:4] == (2, 5, 0)
            and names[index + 7] == "XOR"
            and at(index + 7)[1:4] == (2, 0, 0)
            and names[index + 8] == "MOV"
            and at(index + 8)[1:4] == (0, 1, 0)
            and names[index + 9] == "MOV"
            and at(index + 9)[1:4] == (1, 2, 0)
        ):
            rounds.append(at(index + 1)[4] & MASK)
            mul_const = at(index + 3)[4] & MASK
            index += 10
            continue

        # Accepted state: CMP r0,imm followed by CMP r1,imm
        if (
            names[index] == "CMP"
            and at(index)[1] == 0
            and names[index + 1] == "CMP"
            and at(index + 1)[1] == 1
        ):
            targets[0] = at(index)[4] & MASK
            targets[1] = at(index + 1)[4] & MASK
            index += 2
            continue

        # Payload block: MOV r2,r3 / MOVI r5,K / XOR r2,r5 / MUL r2,M
        #                MOV r5,r3 / ROL r5,13 / XOR r2,r5 / MOV r3,r2
        #                MOVI r4,C / XOR r4,r3 / OUT r4 / ROR r4,8 x3 + OUT
        if (
            names[index] == "MOV"
            and at(index)[1:4] == (2, 3, 0)
            and names[index + 1] == "MOVI"
            and at(index + 1)[1] == 5
            and names[index + 2] == "XOR"
            and at(index + 2)[1:4] == (2, 5, 0)
            and names[index + 3] == "MUL"
            and at(index + 3)[1] == 2
            and names[index + 4] == "MOV"
            and at(index + 4)[1:4] == (5, 3, 0)
            and names[index + 5] == "ROL"
            and at(index + 5)[1] == 5
            and names[index + 6] == "XOR"
            and at(index + 6)[1:4] == (2, 5, 0)
            and names[index + 7] == "MOV"
            and at(index + 7)[1:4] == (3, 2, 0)
            and names[index + 8] == "MOVI"
            and at(index + 8)[1] == 4
            and names[index + 9] == "XOR"
            and at(index + 9)[1:4] == (4, 3, 0)
        ):
            payload_keys.append(at(index + 1)[4] & MASK)
            payload_data.append(at(index + 8)[4] & MASK)
            index += 10
            continue

        # Seed of the payload keystream: MOVI r3,0x5a5a5a5a / XOR r3,r6 / XOR r3,r7
        if (
            names[index] == "MOVI"
            and at(index)[1] == 3
            and names[index + 1] == "XOR"
            and at(index + 1)[1:4] == (3, 6, 0)
            and names[index + 2] == "XOR"
            and at(index + 2)[1:4] == (3, 7, 0)
        ):
            base_xor = at(index)[4] & MASK
            index += 3
            continue

        index += 1

    if len(rounds) != 8 or mul_const is None or set(targets) != {0, 1}:
        raise ValueError("could not recover the Feistel round structure")
    if not payload_data or base_xor is None:
        raise ValueError("could not recover the payload decoder")
    return rounds, mul_const, targets[0], targets[1], base_xor, payload_keys, payload_data


def mix(value: int, key: int, mul: int) -> int:
    return (((((value ^ key) & MASK) * mul) & MASK) ^ rol(value, 13)) & MASK


def invert(rounds, mul, target0, target1):
    r0, r1 = target0, target1
    for key in reversed(rounds):
        # forward: (r0, r1) -> (r1, r0 ^ mix(r1))
        r0, r1 = (r1 ^ mix(r0, key, mul)) & MASK, r0
    return r0, r1


def decode(base_xor, keys, data, mul, r0, r1) -> bytes:
    state = (base_xor ^ r0 ^ r1) & MASK
    out = bytearray()
    for key, constant in zip(keys, data):
        state = mix(state, key, mul)
        out += struct.pack("<I", (constant ^ state) & MASK)
    return bytes(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "bundle",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("spectre_core.zip"),
    )
    args = parser.parse_args()

    with zipfile.ZipFile(args.bundle) as archive:
        names = archive.namelist()
        firmware = archive.read(next(n for n in names if n.endswith("firmware.spc")))
        runner = archive.read(next(n for n in names if n.endswith("spectre_runner")))

    program = parse_firmware(firmware)
    rounds, mul, target0, target1, base_xor, keys, data = extract(program)
    r0, r1 = invert(rounds, mul, target0, target1)
    token = struct.pack("<II", r0, r1)
    payload = decode(base_xor, keys, data, mul, r0, r1)
    flag = FLAG_RE.search(payload)
    if not flag:
        raise ValueError("no containment token in the decoded payload")

    print(f"[+] Firmware: {len(program)} instructions, {len(rounds)} Feistel rounds")
    print(f"[+] Accepted state: r0=0x{target0:08x} r1=0x{target1:08x}")
    print(f"[+] Activation token: {token.decode('latin-1')!r} ({token.hex()})")

    # End-to-end check against an unmodified temporary copy of the runner.
    with tempfile.TemporaryDirectory(prefix="spectre-core-") as directory:
        executable = Path(directory) / "spectre_runner"
        executable.write_bytes(runner)
        executable.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
        firmware_copy = Path(directory) / "firmware.spc"
        firmware_copy.write_bytes(firmware)
        result = subprocess.run(
            [str(executable), str(firmware_copy)],
            input=token,
            capture_output=True,
            check=True,
        )
    if flag.group() not in result.stdout:
        raise ValueError("runner rejected the recovered token")

    print(f"[+] Runner accepted the token and decrypted the payload")
    print(f"[+] FLAG: {flag.group().decode()}")


if __name__ == "__main__":
    main()
