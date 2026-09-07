#!/usr/bin/env python3
import argparse
import os
import re
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BINARY = ROOT / "portfolio"
TARGET_FIRST_BYTE = 0x13


def query(payload: bytes) -> bytes:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        input_path = td_path / "input.bin"
        gdb_path = td_path / "probe.gdb"
        input_path.write_bytes(payload + b"\n")
        gdb_path.write_text(
            "\n".join(
                [
                    "set pagination off",
                    "set confirm off",
                    "handle SIGSEGV nostop noprint pass",
                    "handle SIGILL nostop noprint pass",
                    "set $capture=0",
                    "set $n=0",
                    "break *0x8060c07",
                    "commands",
                    "silent",
                    f"if $capture == 0 && {{unsigned int}}0x806430c == {TARGET_FIRST_BYTE} && {{unsigned int}}0x860d458 == 0x1e",
                    "  set $capture=1",
                    "end",
                    "if $capture == 1",
                    '  printf "CMPBYTE %02x\\n", {unsigned int}0x8064308',
                    "  set $n=$n+1",
                    "  if $n == 30",
                    "    quit",
                    "  end",
                    "end",
                    "continue",
                    "end",
                    f"run < {input_path}",
                ]
            )
            + "\n",
            encoding="ascii",
        )
        result = subprocess.run(
            ["gdb", "-nx", "-q", str(BINARY), "-x", str(gdb_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            text=True,
            cwd=ROOT,
            timeout=10,
        )
    values = [int(match.group(1), 16) for match in re.finditer(r"CMPBYTE ([0-9a-fA-F]{2})", result.stdout)]
    if len(values) != 30:
        raise RuntimeError(result.stdout)
    return bytes(values)


def main() -> None:
    parser = argparse.ArgumentParser(description="Dump the exact 30-byte Stonks final compare stream.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text")
    group.add_argument("--hex")
    args = parser.parse_args()
    payload = bytes.fromhex(args.hex) if args.hex else args.text.encode()
    if len(payload) != 30:
        raise SystemExit(f"payload must be exactly 30 bytes, got {len(payload)}")
    print(query(payload).hex())


if __name__ == "__main__":
    os.environ.setdefault("LC_ALL", "C")
    main()
