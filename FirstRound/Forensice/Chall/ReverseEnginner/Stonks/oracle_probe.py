#!/usr/bin/env python3
import argparse
import os
import re
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BINARY = ROOT / "portfolio"
BREAKPOINT = "0x8061bf0"
TARGET_PTR = "0x8064198"


def query(payload: bytes, offset: int = 0x860D200, count: int = 0x0F) -> bytes:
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
                    "set disassembly-flavor intel",
                    "handle SIGSEGV nostop noprint pass",
                    "handle SIGILL nostop noprint pass",
                    f"break *{BREAKPOINT}",
                    "commands",
                    "silent",
                    "if {unsigned int}0x860d454 == 0x860d200 && {unsigned int}0x860d458 == 0xf",
                    '  printf "ORACLE_CAND\\n"',
                    f"  x/{count}bx {offset:#x}",
                    "end",
                    f"if {{unsigned int}}0x860d454 == {TARGET_PTR}",
                    "  quit",
                    "end",
                    "continue",
                    "end",
                    f"run < {input_path}",
                ]
            )
            + "\n",
            encoding="ascii",
        )
        try:
            result = subprocess.run(
                ["gdb", "-nx", "-q", str(BINARY), "-x", str(gdb_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
                text=True,
                cwd=ROOT,
                timeout=24,
            )
            stdout = result.stdout
        except subprocess.TimeoutExpired as exc:
            stdout = (exc.stdout or b"").decode("utf-8", errors="replace")

    if "ORACLE_CAND" not in stdout:
        raise RuntimeError(stdout)
    dump = stdout.rsplit("ORACLE_CAND", 1)[1]
    values = []
    for line in dump.splitlines():
        match = re.match(r"0x[0-9a-fA-F]+(?:\s+<[^>]+>)?:\s*(.*)$", line)
        if match:
            values.extend(int(part, 16) for part in re.findall(r"0x[0-9a-fA-F]{2}", match.group(1)))
    if not values:
        raise RuntimeError(result.stdout)
    return bytes(values)


def parse_payload(args: argparse.Namespace) -> bytes:
    if args.hex:
        return bytes.fromhex(args.hex)
    if args.text is not None:
        return args.text.encode()
    if args.file:
        return Path(args.file).read_bytes().rstrip(b"\n")
    raise SystemExit("provide --text, --hex, or --file")


def main() -> None:
    parser = argparse.ArgumentParser(description="Dump Stonks VM bytes at the final target compare.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text")
    group.add_argument("--hex")
    group.add_argument("--file")
    parser.add_argument("--offset", type=lambda x: int(x, 0), default=0x860D200)
    parser.add_argument("--count", type=lambda x: int(x, 0), default=0x0F)
    args = parser.parse_args()

    payload = parse_payload(args)
    if len(payload) != 30:
        raise SystemExit(f"payload must be exactly 30 bytes, got {len(payload)}")
    dumped = query(payload, args.offset, args.count)
    print(dumped.hex())


if __name__ == "__main__":
    os.environ.setdefault("LC_ALL", "C")
    main()
