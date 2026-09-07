#!/usr/bin/env python3
"""Symbolically recover the input accepted by Bl4d3.exe."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

logging.getLogger("angr").setLevel(logging.CRITICAL)
logging.getLogger("cle").setLevel(logging.CRITICAL)

try:
    import angr
    import claripy
except ImportError as exc:
    raise SystemExit(
        "angr is required: python3 -m pip install angr"
    ) from exc


IMAGE_BASE = 0x140000000
MAIN = IMAGE_BASE + 0x1000
SUCCESS = IMAGE_BASE + 0x4CEA
FAILURE = IMAGE_BASE + 0x4CFA
INVALID_LENGTH = IMAGE_BASE + 0x1030
FLAG_LENGTH = 39


def recover(binary: Path) -> str:
    project = angr.Project(str(binary), auto_load_libs=False)
    chars = [claripy.BVS(f"flag_{i}", 8) for i in range(FLAG_LENGTH)]
    symbolic_flag = claripy.Concat(*chars)

    # Call main(2, argv) directly so the Windows CRT does not need emulation.
    argv = 0x600000
    flag_address = 0x500000
    state = project.factory.call_state(MAIN, 2, argv)
    state.memory.store(
        argv, claripy.BVV(0, 64), endness=project.arch.memory_endness
    )
    state.memory.store(
        argv + 8,
        claripy.BVV(flag_address, 64),
        endness=project.arch.memory_endness,
    )
    state.memory.store(flag_address, symbolic_flag)
    state.memory.store(flag_address + FLAG_LENGTH, claripy.BVV(0, 8))

    for char in chars:
        state.solver.add(char >= 0x20, char <= 0x7E)
    for index, value in enumerate(b"FlagY{"):
        state.solver.add(chars[index] == value)
    state.solver.add(chars[-1] == ord("}"))
    state.options.add(angr.options.LAZY_SOLVES)

    manager = project.factory.simulation_manager(state)
    manager.explore(find=SUCCESS, avoid=[FAILURE, INVALID_LENGTH])
    if not manager.found:
        raise RuntimeError("no satisfying input reached the success block")

    recovered = manager.found[0].solver.eval(symbolic_flag, cast_to=bytes)
    return recovered.decode("ascii")


def main() -> None:
    default_binary = Path(__file__).resolve().parent / "extracted" / "Bl4d3.exe"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "binary",
        nargs="?",
        type=Path,
        default=default_binary,
        help="path to Bl4d3.exe",
    )
    args = parser.parse_args()
    if not args.binary.is_file():
        parser.error(f"binary not found: {args.binary}")

    flag = recover(args.binary.resolve())
    print(f"[+] FLAG: {flag}")


if __name__ == "__main__":
    main()
