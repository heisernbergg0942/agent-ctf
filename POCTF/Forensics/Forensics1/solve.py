#!/usr/bin/env python3
"""
POCTF 2026 - FOR-100 "Everything Left Open" (Wave 1, Forensics)

Recovers the flag from a Firefox profile artifact: the unsubmitted form state
is preserved in sessionstore-backups/recovery.jsonlz4 (mozLz40 wrapper + LZ4
block + JSON).

Usage:
    python3 solve.py left-open-profile-team-XXX.zip
    python3 solve.py ./extracted/k-vance-profile
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
import zipfile

try:
    import lz4.block
except ImportError:  # pragma: no cover
    sys.exit("[-] need python3-lz4 (pip install lz4)")

MAGIC = b"mozLz40\x00"
FLAG_RE = re.compile(rb"[A-Za-z0-9_]{2,12}\{[^}\r\n]{4,200}\}")
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extracted")


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def extract(artifact):
    """Return a directory to analyse (extracts archives, copies loose profiles)."""
    os.makedirs(OUTDIR, exist_ok=True)
    if os.path.isdir(artifact):
        return artifact

    name = os.path.basename(artifact)
    dest = os.path.join(OUTDIR, os.path.splitext(name)[0])
    if os.path.isdir(dest) and os.listdir(dest):
        print(f"[*] reusing existing extraction: {dest}")
        return dest

    print(f"[*] sha256({name}) = {sha256(artifact)}")
    if zipfile.is_zipfile(artifact):
        with zipfile.ZipFile(artifact) as z:
            for info in z.infolist():
                print(f"    {info.file_size:>8}  {info.filename}")
            z.extractall(dest)
    else:
        # tar/other -> let tarfile or shutil handle it
        import tarfile
        if tarfile.is_tarfile(artifact):
            with tarfile.open(artifact) as t:
                t.extractall(dest)
        else:
            os.makedirs(dest, exist_ok=True)
            shutil.copy2(artifact, dest)
    return dest


def walk_files(root):
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            yield os.path.join(dirpath, fn)


def mozlz4_decompress(raw):
    """8-byte magic + 4-byte LE size + LZ4 block."""
    if not raw.startswith(MAGIC):
        raise ValueError("not a mozLz4 container")
    size = int.from_bytes(raw[8:12], "little")
    return lz4.block.decompress(raw[12:], uncompressed_size=size)


def find_flags(obj, path="", hits=None):
    """Recursively collect (json_path, value) for flag-shaped strings."""
    if hits is None:
        hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            find_flags(v, f"{path}.{k}" if path else str(k), hits)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            find_flags(v, f"{path}[{i}]", hits)
    elif isinstance(obj, str):
        if FLAG_RE.search(obj.encode("utf-8", "replace")):
            hits.append((path, obj))
    return hits


def main():
    ap = argparse.ArgumentParser(description="POCTF Everything Left Open solver")
    ap.add_argument("artifact", help="zip artifact or extracted Firefox profile dir")
    ap.add_argument("--json-out", default=os.path.join(OUTDIR, "recovery.json"),
                    help="dump of decoded session JSON")
    args = ap.parse_args()

    root = extract(args.artifact)
    print(f"[*] analysing: {root}")

    # 1) Inventory
    files = list(walk_files(root))
    print(f"[*] {len(files)} files")

    candidates = []   # (json_path, flag)
    decoded_any = False

    for f in files:
        try:
            with open(f, "rb") as fh:
                head = fh.read(len(MAGIC))
                fh.seek(0)
                raw = fh.read()
        except OSError:
            continue

        if head == MAGIC or f.endswith((".jsonlz4", ".mozlz4")):
            print(f"[*] mozLz4 container: {f} ({len(raw)} bytes)")
            try:
                data = mozlz4_decompress(raw)
            except Exception as e:
                print(f"    [-] decode failed: {e}")
                continue
            decoded_any = True
            try:
                obj = json.loads(data.decode("utf-8", "replace"))
                if args.json_out:
                    os.makedirs(os.path.dirname(args.json_out), exist_ok=True)
                    with open(args.json_out + "." + os.path.basename(f) + ".json", "wb") as out:
                        out.write(data)
                for jpath, val in find_flags(obj):
                    print(f"    [+] flag-shaped value at {jpath}")
                    candidates.append((jpath, val))
                # always surface formdata blocks: that is where the challenge hides it
                for w in obj.get("windows", []) if isinstance(obj, dict) else []:
                    for t in w.get("tabs", []):
                        for e in t.get("entries", []):
                            fd = e.get("formdata")
                            if fd:
                                print(f"    [*] formdata on {e.get('url', '?')}:")
                                print(json.dumps(fd, indent=2)[:4000])
            except Exception as e:
                print(f"    [-] json parse failed: {e}")
                for m in FLAG_RE.finditer(data):
                    candidates.append((os.path.basename(f), m.group().decode("utf-8", "replace")))

    # 2) Fallback: raw scan of every file (bounded)
    if not candidates:
        print("[*] no flag in decoded session; raw scanning all files")
        for f in files:
            try:
                with open(f, "rb") as fh:
                    blob = fh.read(8 << 20)
            except OSError:
                continue
            for m in FLAG_RE.finditer(blob):
                s = m.group().decode("utf-8", "replace")
                if "{" in s:
                    candidates.append((os.path.basename(f) + "@raw", s))

    if not candidates:
        print("[-] no flag candidates found")
        return 1

    # 3) De-duplicate, prefer sessionstore/formdata sources
    seen, ordered = set(), []
    for src, val in candidates:
        if val in seen:
            continue
        seen.add(val)
        ordered.append((src, val))
    ordered.sort(key=lambda p: (0 if "formdata" in p[0] else 1, len(p[1])))

    for src, val in ordered:
        print(f"[*] candidate from {src}: {val}")

    flag = ordered[0][1]
    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
