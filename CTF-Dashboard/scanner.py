"""scanner.py — scan the CTF-SanBox workspace and build a challenge index.

A directory counts as a *challenge* if it directly contains any of:
  solve.py / solve*.py / exploit*.py / writeup.md / flag.txt
Nested challenge dirs are reported at their outermost qualifying level.

Only the top-level competition roots listed in COMPETITION_ROOTS are scanned.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

WORKSPACE = Path(
    os.environ.get("CTF_DASHBOARD_WORKSPACE", Path(__file__).resolve().parent.parent)
).resolve()

COMPETITIONS_CONFIG = WORKSPACE / ".ctf-competitions.json"

COMPETITION_ROOTS = [
    "FirstRound",
    "FinalRound",
    "MetaCTF",
    "PicoCTF",
    "HTB_CTF",
    "Test",
    "FLAG_YARD",
    "BlackHATCTF",
    "Web",
    "Crypto",
    "Forensice",
    "CTF_Challenges_Builder",
    "LAB",
]


def competition_roots() -> list[str]:
    """Built-in roots plus user-created ones (persisted in .ctf-competitions.json)."""
    extra: list[str] = []
    try:
        data = json.loads(COMPETITIONS_CONFIG.read_text())
        extra = [x for x in data.get("competitions", []) if isinstance(x, str)]
    except (OSError, json.JSONDecodeError):
        pass
    return COMPETITION_ROOTS + [x for x in extra if x not in COMPETITION_ROOTS]


def add_competition(name: str, categories: list[str]) -> None:
    """Persist a user-created competition so future scans include it."""
    try:
        data = json.loads(COMPETITIONS_CONFIG.read_text())
        if not isinstance(data, dict):
            data = {}
    except (OSError, json.JSONDecodeError):
        data = {}
    comps = data.setdefault("competitions", [])
    if name not in comps:
        comps.append(name)
    cats = data.setdefault("categories", {})
    cats[name] = categories
    tmp = COMPETITIONS_CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
    tmp.replace(COMPETITIONS_CONFIG)


def categories_for(competition: str) -> list[str]:
    try:
        data = json.loads(COMPETITIONS_CONFIG.read_text())
        return list(data.get("categories", {}).get(competition, []))
    except (OSError, json.JSONDecodeError):
        return []

SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__", "extracted",
    ".claude", ".opencode", ".codex", ".agents", "dist", "build",
    ".playwright-cli", ".tools", ".ctf-trash",
}

FLAG_RE = re.compile(
    r"\b(MPTC|HTB|MetaCTF|picoCTF|CTF|flag)\{[^\r\n{}]{1,200}\}", re.IGNORECASE
)

MAX_DEPTH = 6


def _has_solver(d: Path) -> list[str]:
    out = []
    try:
        for f in sorted(os.listdir(d)):
            lf = f.lower()
            if f.endswith(".py") and (
                lf.startswith("solve") or lf.startswith("exploit")
            ):
                out.append(f)
    except OSError:
        pass
    return out


def _detect_flag(d: Path) -> str | None:
    """Return the first flag-looking string found in flag.txt or writeup.md."""
    for name in ("flag.txt", "writeup.md"):
        p = d / name
        try:
            if p.is_file() and p.stat().st_size < 2_000_000:
                head = p.read_text(errors="ignore")[:200_000]
                m = FLAG_RE.search(head)
                if m:
                    return m.group(0)
        except OSError:
            continue
    return None


def _category_for(rel: Path) -> str:
    parts = rel.parts
    if "Chall" in parts:
        i = parts.index("Chall")
        # Web/Chall/<name>          → category is the segment before "Chall"
        # Forensice/Chall/<cat>/<name> → category is the segment after "Chall"
        if len(parts) == i + 2:
            return parts[i - 1] if i > 0 else "Misc"
        return parts[i + 1] if len(parts) > i + 1 else "Misc"
    if len(parts) > 1:
        return parts[1]
    return "Misc"


def scan() -> list[dict]:
    """Walk all competition roots (built-in + user-created) and return challenges."""
    challenges: list[dict] = []
    for root in competition_roots():
        base = WORKSPACE / root
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(
                d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")
            )
            d = Path(dirpath)
            depth = len(d.relative_to(base).parts) if d != base else 0
            if depth > MAX_DEPTH:
                dirnames[:] = []
                continue

            solvers = _has_solver(d)
            has_writeup = "writeup.md" in filenames
            has_flagfile = "flag.txt" in filenames
            if not (solvers or has_writeup or has_flagfile):
                continue

            rel = d.relative_to(WORKSPACE)
            challenges.append({
                "path": str(rel),
                "competition": root,
                "name": d.name,
                "category": _category_for(rel),
                "solvers": solvers,
                "has_writeup": has_writeup,
                "has_flagfile": has_flagfile,
                "flag": _detect_flag(d),
                "mtime": int(d.stat().st_mtime),
            })
            # outermost dir wins; don't descend into a detected challenge
            dirnames[:] = []
    challenges.sort(key=lambda c: (c["competition"], c["category"], c["name"].lower()))
    return challenges


if __name__ == "__main__":
    import json
    print(json.dumps(scan(), indent=2))
