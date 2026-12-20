#!/usr/bin/env python3
"""Verify the CTF skill installation against skills-lock.json.

Three independent checks per locked skill:
  1. PRESENT    - a SKILL.md exists in a known skill root (repo-local or user-scope)
  2. FRONTMATTER- the file exposes YAML frontmatter with `name` and `description`
  3. HASH       - sha256(SKILL.md) equals the locked computedHash (provenance pin)

Exit code 0 when PRESENT+FRONTMATTER hold for every locked skill; hash drift is
reported but only fails with --strict. Use --update-lock to re-pin the lock file
to the content that is actually installed.

Usage:
    python3 scripts/verify_skills.py [--repo DIR] [--strict] [--update-lock] [-v]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
LABEL_W = 14
NAME_W = 34


def skill_roots(repo: Path) -> list[Path]:
    home = Path.home()
    cands = [
        repo / ".opencode" / "skills",
        repo / ".agents" / "skills",
        repo / ".claude" / "skills",
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".config" / "opencode" / "skills",
        home / ".config" / "opencode" / "skill",
    ]
    seen, out = set(), []
    for c in cands:
        if not c.exists():
            continue
        key = os.path.realpath(c)
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
    return out


def find_skill_md(root: Path, name: str) -> list[Path]:
    hits: list[Path] = []
    direct = root / name / "SKILL.md"
    if direct.is_file():
        hits.append(direct)
    if root.is_dir():
        try:
            for entry in root.iterdir():  # bundled: <root>/<bundle>/<name>/SKILL.md
                if entry.is_dir() and not entry.is_symlink():
                    nested = entry / name / "SKILL.md"
                    if nested.is_file():
                        hits.append(nested)
        except OSError:
            pass
    return hits


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frontmatter(path: Path) -> dict[str, str]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            k, _, v = line.partition(":")
            fields[k.strip().lower()] = v.strip().strip("\"'")
    return fields


def broken_links(root: Path) -> list[str]:
    out: list[str] = []
    if not root.exists():
        return out
    if root.is_symlink() and not root.exists():
        return [f"{root} -> {os.readlink(root)} (dangling)"]
    try:
        for e in root.iterdir():
            if e.is_symlink() and not e.exists():
                out.append(f"{e} -> {os.readlink(e)} (dangling)")
    except OSError:
        pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--strict", action="store_true", help="fail on hash drift")
    ap.add_argument("--update-lock", action="store_true", help="re-pin lock hashes to installed files")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    lock_path = repo / "skills-lock.json"
    if not lock_path.is_file():
        print(f"[!] no skills-lock.json in {repo}")
        return 1
    lock_doc = json.loads(lock_path.read_text(encoding="utf-8"))
    lock = lock_doc["skills"]
    roots = skill_roots(repo)

    print(f"repo    : {repo}")
    print(f"locked  : {len(lock)} skills")
    print("roots   :")
    for r in roots:
        print(f"  - {r}")
    if not any(r.exists() for r in roots):
        print("[!] no skill root exists")
    print()

    missing, no_fm, drift, ok_hash = [], [], [], []
    new_hashes: dict[str, str] = {}

    print(f"{'STATUS':<{LABEL_W}}{'SKILL':<{NAME_W}}LOCATION")
    print("-" * 100)
    for name in sorted(lock):
        entry = lock[name]
        expected = entry.get("computedHash", "")
        found = []
        for root in roots:
            for p in find_skill_md(root, name):
                if p not in found:
                    found.append(p)
        if not found:
            missing.append(name)
            print(f"{'MISSING':<{LABEL_W}}{name:<{NAME_W}}-")
            continue

        path, digest = found[0], sha256(found[0])
        hash_ok = any(sha256(p) == expected for p in found)
        fm = frontmatter(path)
        fm_ok = bool(fm.get("name")) and bool(fm.get("description"))

        if not fm_ok:
            no_fm.append(name)
        if hash_ok:
            ok_hash.append(name)
            status = "OK"
        else:
            drift.append(name)
            status = "HASH-DRIFT"
        new_hashes[name] = digest
        print(f"{status:<{LABEL_W}}{name:<{NAME_W}}{path}")
        if args.verbose and not hash_ok:
            print(f"{'':<{LABEL_W}}{'':<{NAME_W}}locked {expected[:16]}… installed {digest[:16]}…")
        if not fm_ok:
            print(f"{'':<{LABEL_W}}{'':<{NAME_W}}frontmatter fields: {sorted(fm)}")

    # skills on disk but not described by the lock
    extra: dict[str, Path] = {}
    for root in roots:
        if not root.is_dir():
            continue
        try:
            entries = list(root.iterdir())
        except OSError:
            continue
        for e in entries:
            p = e / "SKILL.md"
            if p.is_file() and e.name not in lock:
                extra.setdefault(e.name, p)
            elif e.is_dir() and not e.is_symlink():
                try:
                    for sub in e.iterdir():
                        sp = sub / "SKILL.md"
                        if sp.is_file() and sub.name not in lock:
                            extra.setdefault(sub.name, sp)
                except OSError:
                    pass

    if extra:
        print(f"\nunlocked skills on disk ({len(extra)}):")
        for n, p in sorted(extra.items()):
            print(f"  + {n:<{NAME_W}}{p}")

    bad_links = [b for r in roots for b in broken_links(r)]
    if bad_links:
        print("\nbroken symlinks:")
        for b in bad_links:
            print(f"  ! {b}")

    total = len(lock)
    print("\nsummary")
    print(f"  present      : {total - len(missing)}/{total}")
    print(f"  frontmatter  : {total - len(no_fm)}/{total}")
    print(f"  hash pinned  : {len(ok_hash)}/{total}")
    if drift:
        print(f"  drift        : {', '.join(sorted(drift))}")
    if missing:
        print(f"  missing      : {', '.join(missing)}")
    print(f"  unlocked     : {len(extra)} additional skills available")

    if args.update_lock and new_hashes:
        for n, digest in new_hashes.items():
            if n in lock:
                lock[n]["computedHash"] = digest
        lock_path.write_text(json.dumps(lock_doc, indent=2) + "\n", encoding="utf-8")
        print(f"\n[+] re-pinned {len(new_hashes)} hashes in {lock_path}")

    hard_fail = bool(missing or no_fm)
    if args.strict and drift:
        hard_fail = True
    return 0 if not hard_fail else 1


if __name__ == "__main__":
    sys.exit(main())
