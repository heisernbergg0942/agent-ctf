#!/usr/bin/env python3
"""Solve script for the Loose Ends forensics challenge (MetaCTF).

The attacker exfiltrated the internal `payflow-core.git` repository over the
local git smart-protocol (HTTP) from 10.13.37.1:8080. A prior commit
("ci: wire up staging deploy env") had committed `deploy/.env.staging`
containing the settlement HMAC signing key — which is the flag.

This script extracts the git packfile from the pcap, unpacks the objects,
and prints the flag.
"""

import os
import re
import subprocess
import sys

PCAP = "loose_ends.pcap"
FLAG_RE = re.compile(r"SkillBit\{[0-9a-f]{32}\}")


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def extract_pack(pcap, outdir):
    """Extract the git-upload-pack response body and pull the sideband pack."""
    os.makedirs(outdir, exist_ok=True)
    # export the git-upload-pack response object via tshark
    subprocess.run(
        ["tshark", "-r", pcap, "--export-objects", "http,./.loose_ends_http"],
        capture_output=True,
    )
    # find the response body (the larger git-upload-pack object)
    candidates = []
    for root, _, files in os.walk("./.loose_ends_http"):
        for f in files:
            if f.startswith("git-upload-pack"):
                candidates.append(os.path.join(root, f))
    candidates.sort(key=lambda p: os.path.getsize(p), reverse=True)
    if not candidates:
        raise SystemExit("[-] no git-upload-pack object found")

    data = open(candidates[0], "rb").read()
    # parse pkt-lines; concatenate sideband(0x01) payloads into the pack
    pack = b""
    i = 0
    while i + 4 <= len(data):
        ln = data[i:i + 4]
        if ln == b"0000":
            i += 4
            continue
        try:
            length = int(ln, 16)
        except ValueError:
            break
        if length == 0:
            i += 4
            continue
        body = data[i + 4:i + length]
        if body and body[0] == 1:  # sideband pack data
            pack += body[1:]
        i += length

    if not pack.startswith(b"PACK"):
        raise SystemExit("[-] failed to reconstruct pack data")
    pack_path = os.path.join(outdir, "pack.pack")
    open(pack_path, "wb").write(pack)
    return pack_path


def unpack(pack_path, outdir):
    import shutil
    pack_path = os.path.abspath(pack_path)
    gitdir = os.path.abspath(os.path.join(outdir, "repo"))
    os.makedirs(gitdir, exist_ok=True)
    env = dict(os.environ, GIT_DIR=gitdir)
    run(["git", "init", "-q"], env=env)
    pack_dir = os.path.join(gitdir, "objects", "pack")
    os.makedirs(pack_dir, exist_ok=True)
    dest = os.path.join(pack_dir, "pack.pack")
    shutil.copy(pack_path, dest)
    r = run(["git", "index-pack", dest], env=env, cwd=gitdir)
    if r.returncode != 0:
        raise SystemExit(f"[-] index-pack failed: {r.stderr}")
    return gitdir


def dump_blobs(gitdir):
    out = run(
        ["git", "cat-file", "--batch-all-objects", "--batch-check=%(objecttype) %(objectname)"],
        env=dict(os.environ, GIT_DIR=gitdir),
        cwd=gitdir,
    ).stdout
    blobs = []
    for line in out.splitlines():
        typ, sha = line.split()
        if typ == "blob":
            blobs.append(sha)
    for sha in blobs:
        content = run(["git", "cat-file", "blob", sha],
                      env=dict(os.environ, GIT_DIR=gitdir), cwd=gitdir).stdout
        m = FLAG_RE.search(content)
        if m:
            return m.group(0)
    return None


def main():
    workdir = sys.argv[1] if len(sys.argv) > 1 else "."
    pcap = os.path.join(workdir, PCAP)
    pack = extract_pack(pcap, workdir)
    print(f"[+] reconstructed pack: {pack} ({os.path.getsize(pack)} bytes)")
    gitdir = unpack(pack, workdir)
    flag = dump_blobs(gitdir)
    if flag:
        print(f"[+] FLAG: {flag}")
    else:
        raise SystemExit("[-] flag not found in any blob")


if __name__ == "__main__":
    main()
