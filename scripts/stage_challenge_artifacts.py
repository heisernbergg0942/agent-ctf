#!/usr/bin/env python3
"""
Stage challenge artifacts out of the competition directories.

Keeps, inside competition dirs:
  - writeup.md  (any case)
  - solve* / exploit*            (the solver scripts)
  - notes.md, STATUS.md, Description.txt, README.md, flag.txt
  - any plain-text note/doc small enough to be analysis rather than evidence

Moves everything else (archives, memory images, binaries, pcaps, vendored
node_modules, build output, ...) into a trash directory, preserving the relative
path so anything can be moved straight back.

Infrastructure is NEVER touched: repo-root config, tooling dirs, HTB_CTF
(separate git repo), and .git itself.

Usage:
    python3 scripts/stage_challenge_artifacts.py            # dry run (default)
    python3 scripts/stage_challenge_artifacts.py --apply    # actually move
    python3 scripts/stage_challenge_artifacts.py --restore  # move everything back
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parent.parent
TRASH = REPO.parent / "CTF-SanBox-trash"

# Competition directories whose artifacts may be staged away.
# Anything NOT in this list is left completely alone.
CHALLENGE_DIRS = [
    "Angkor_CTF", "BlackHAT", "BlackHATCTF", "BugBounty",
    "CodexFunctionalTest", "Crypto", "CSCV-2026", "CTFception",
    "CVE_labs", "FinalRound", "FirstRound", "FLAG_YARD", "ForbiddenSix",
    "Forensice", "forensic_workspace", "GovWare2026", "Hackthebox_Lab",
    "Homes_HTB", "HTB_LAB", "LAB", "LMC_lastwin", "lunatic", "MetaCTF",
    "Null_CTF_Final", "NULL_ORIGEN", "output", "PicoCTF", "PromtEngineer",
    "Quadratic CRT", "research", "SCC_CTF", "Test", "Test101", "Test11",
    "verifiable delay", "vLAB", "Web",
]

# Never touched, even if nested inside a challenge dir.
PROTECTED_DIRS = {
    ".git", "HTB_CTF", "CTF-Dashboard", "ctf-platform", "scripts", "docs",
    "CTF_Challenges_Builder", "llm-wiki", "CTF_Training", "public",
    ".agents", ".claude", ".codex", ".opencode", ".obsidian", "wordlists",
}

# Filenames kept inside challenge dirs (case-insensitive exact match).
KEEP_NAMES = {
    "writeup.md", "notes.md", "status.md", "readme.md", "description.txt",
    "flag.txt", "requirements.txt",
}

# Filename prefixes kept (case-insensitive) — the solver scripts.
KEEP_PREFIXES = ("solve", "exploit")

# Suffixes always kept: source and notes are the analysis record.
KEEP_SUFFIXES = {".md", ".sage"}

# A text file bigger than this is evidence (wordlist, dump), not a note.
TEXT_KEEP_MAX = 256 * 1024

# Artifacts a verified solver needs as INPUT. Staging these breaks `verify.sh`
# and makes a "verified solved" claim unreproducible, so they are pinned here.
# Learned the hard way: the first staging run moved death_note, senpai and the
# roll_*.enc rolls, and three known-good reruns started failing.
PINNED_INPUTS = {
    "FirstRound/PWN/SenpaiNoticeMe/senpai",
    "FirstRound/Forensice/Chall/ReverseEnginner/Deathnote/death_note",
}

# Glob patterns (repo-relative) for solver inputs that must stay.
PINNED_GLOBS = (
    "FirstRound/Crypto/AquaraPhotoBomb/dist/roll_*.enc",
)


def is_protected(rel: Path) -> bool:
    return bool(set(rel.parts) & PROTECTED_DIRS)


def should_keep(p: Path) -> bool:
    rel_s = p.relative_to(REPO).as_posix()

    # Pinned solver inputs: moving these breaks verify.sh.
    if rel_s in PINNED_INPUTS:
        return True
    for pat in PINNED_GLOBS:
        if PurePosixPath(rel_s).match(pat):
            return True

    name = p.name.lower()

    if name in KEEP_NAMES:
        return True
    if name.startswith(KEEP_PREFIXES):
        return True
    if p.suffix.lower() in KEEP_SUFFIXES:
        return True

    # Keep small .py/.txt/.json next to a writeup: usually helper/analysis.
    if p.suffix.lower() in {".py", ".txt", ".json", ".c", ".sh"}:
        try:
            if p.stat().st_size <= TEXT_KEEP_MAX:
                return True
        except OSError:
            return False

    return False


def collect() -> list[Path]:
    victims: list[Path] = []

    for top in CHALLENGE_DIRS:
        root = REPO / top
        if not root.is_dir():
            continue
        for p in root.rglob("*"):
            if not p.is_file() or p.is_symlink():
                continue
            rel = p.relative_to(REPO)
            if is_protected(rel):
                continue
            if should_keep(p):
                continue
            victims.append(p)

    return victims


def human(n: float) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"


def do_stage(victims: list[Path], apply: bool) -> None:
    total = 0
    moved = 0
    errors = 0

    for p in victims:
        try:
            size = p.stat().st_size
        except OSError:
            continue
        total += size

        if not apply:
            continue

        rel = p.relative_to(REPO)
        dest = TRASH / rel
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dest))
            moved += 1
        except (OSError, shutil.Error) as e:
            print(f"  SKIP (cannot move): {rel} -> {e}", file=sys.stderr)
            errors += 1

    verb = "Moved" if apply else "Would move"
    print(f"\n{verb} {moved if apply else len(victims)} files, {human(total)}")
    if apply:
        print(f"Trash: {TRASH}")
        if errors:
            print(f"{errors} file(s) could not be moved (likely root-owned).")


def do_restore() -> None:
    if not TRASH.is_dir():
        print(f"No trash dir at {TRASH}")
        return
    n = 0
    for p in TRASH.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(TRASH)
        dest = REPO / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(p), str(dest))
        n += 1
    print(f"Restored {n} files to {REPO}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="actually move files")
    ap.add_argument("--restore", action="store_true", help="move everything back")
    ap.add_argument("--list", action="store_true", help="print every path")
    args = ap.parse_args()

    if args.restore:
        do_restore()
        return 0

    victims = collect()

    if args.list:
        for p in victims:
            print(p.relative_to(REPO))

    # Show the biggest offenders so the scope is obvious before applying.
    sized = []
    for p in victims:
        try:
            sized.append((p.stat().st_size, p))
        except OSError:
            pass
    sized.sort(reverse=True)

    print("Largest 20 staged files:")
    for size, p in sized[:20]:
        print(f"  {human(size):>10}  {p.relative_to(REPO)}")

    do_stage(victims, args.apply)

    if not args.apply:
        print("\nDRY RUN — re-run with --apply to move these files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
