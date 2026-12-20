#!/usr/bin/env python3
"""Recover Bastion Sentinel's DFA-accepted activation key and run it locally."""

import argparse
import os
import re
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path


DFA_OFFSET = 0x3260
STATE_COUNT = 8
FLAG_RE = re.compile(rb"AJCCBC\{[^}]+\}")


def recover_key(binary: bytes) -> bytes:
    dfa = binary[DFA_OFFSET : DFA_OFFSET + STATE_COUNT * 256]
    if len(dfa) != STATE_COUNT * 256:
        raise ValueError("truncated DFA table")

    allowed = [
        b"AUTH-"[index : index + 1]
        if index < 5
        else b"-"
        if index in (9, 14)
        else b"0123456789"
        for index in range(19)
    ]
    states = {0}
    parents: list[dict[int, tuple[int, int]]] = []
    for characters in allowed:
        next_states: dict[int, tuple[int, int]] = {}
        for state in states:
            for character in characters:
                successor = dfa[state * 256 + character]
                if successor != 0xFF and successor not in next_states:
                    next_states[successor] = (state, character)
        parents.append(next_states)
        states = set(next_states)

    final_state = 7
    if final_state not in states:
        raise ValueError("no DFA-accepted key found")
    output = []
    for parent in reversed(parents):
        final_state, character = parent[final_state]
        output.append(character)
    return bytes(reversed(output))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "bundle",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("bastion_sentinel.zip"),
    )
    args = parser.parse_args()
    with zipfile.ZipFile(args.bundle) as archive:
        binary_name = next(name for name in archive.namelist() if name.endswith("bastion_agent"))
        binary = archive.read(binary_name)

    key = recover_key(binary)
    # Run an exact temporary copy; the original evidence is never changed.
    with tempfile.TemporaryDirectory(prefix="bastion-sentinel-") as directory:
        executable = Path(directory) / "bastion_agent"
        executable.write_bytes(binary)
        executable.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
        result = subprocess.run([str(executable), key.decode()], check=True, capture_output=True)
    flag = FLAG_RE.search(result.stdout)
    if not flag:
        raise ValueError("accepted binary execution did not return a containment token")

    print(f"[+] DFA activation key: {key.decode()}")
    print(f"[+] FLAG: {flag.group().decode()}")


if __name__ == "__main__":
    main()
