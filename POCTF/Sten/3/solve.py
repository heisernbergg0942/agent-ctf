#!/usr/bin/env python3
"""
POCTF 2026 Wave 2 - "Commit to Memory" (Steganography, 128 pts)

The git bundle holds 60 commits / 61 blobs / 60 trees. Every blob and every
commit message is boring, and grep/strings find nothing - because the payload
is in the commit *timestamps*, not in any object content.

Covert channel:
    delta_i = commit_timestamp[i+1] - commit_timestamp[i]
    delta_i is one printable ASCII character

Each commit is a single character of the flag; the first commit's timestamp is
just the epoch base.

Usage:
    python3 solve.py commits-team-1486.bundle
    python3 solve.py ./repo            # already-cloned repo
"""
import os
import shutil
import subprocess
import sys
import tempfile


def commit_times(path):
    fmt = "%at"  # author timestamp, Unix seconds
    if os.path.isdir(path):
        repo = path
        tmp = None
    else:
        tmp = tempfile.mkdtemp(prefix="ctm_")
        repo = os.path.join(tmp, "repo")
        subprocess.run(["git", "clone", "-q", os.path.abspath(path), repo],
                       check=True, capture_output=True)
    # the bundle's HEAD points at a ref name the clone does not create
    # locally, so query all refs (origin/main) rather than HEAD
    out = subprocess.check_output(
        ["git", "-C", repo, "log", "--all", "--format=" + fmt, "--reverse"]
    ).decode().split()
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    return [int(x) for x in out]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "commits-team-1486.bundle"
    ts = commit_times(path)
    print(f"[*] {path}: {len(ts)} commits, span {ts[-1]-ts[0]}s")
    deltas = [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]
    bad = [(i, d) for i, d in enumerate(deltas) if not 32 <= d <= 126]
    flag = "".join(chr(d) for d in deltas)
    print(f"[*] {len(deltas)} inter-commit deltas -> "
          f"{'all printable ASCII' if not bad else f'{len(bad)} out of range'}")
    print(f"[+] FLAG: {flag}")
    nonce = flag[flag.find("{") + 1: -1] if "{" in flag else ""
    if nonce:
        print(f"[*] nonce: {nonce}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
