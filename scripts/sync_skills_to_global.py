#!/usr/bin/env python3
"""Make the Hermes-authored CTF/security skills global.

Hermes keeps its skills under ~/.hermes/skills (namespaced subdirs).  The workspace's
agent CLIs (Codex / OpenCode / Claude) read the shared library /home/kali/.agents/skills
— the repo's .agents/skills, .claude/skills and .codex/skills are symlinks to it, so one
copy serves them all.  This script globs the Hermes ctf-*/security-* skills into that
library, copying only when the global copy is missing or older/divergent, after a backup.
"""
import hashlib
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

HERMES = Path("/home/kali/.hermes/skills")
GLOBAL = Path("/home/kali/.agents/skills")
PATTERNS = ("ctf-*", "security-*")
BACKUP = Path(f"/tmp/agents-skills-backup-{int(time.time())}.tar.gz")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    srcs = {}
    for pat in PATTERNS:
        for sk in HERMES.rglob(pat):
            if sk.is_dir() and (sk / "SKILL.md").exists():
                srcs[sk.name] = sk
    print(f"[*] {len(srcs)} Hermes ctf-*/security-* skills found")

    if not BACKUP.exists():
        with tarfile.open(BACKUP, "w:gz") as tf:
            tf.add(GLOBAL, arcname="agents-skills")
        print(f"[*] backup of the global library -> {BACKUP} "
              f"({BACKUP.stat().st_size/1e6:.1f} MB)")

    added, updated, same, errs = [], [], [], []
    for name, src in sorted(srcs.items()):
        dst = GLOBAL / name
        try:
            if not dst.exists():
                shutil.copytree(src, dst)
                added.append(name)
            elif sha(src / "SKILL.md") == sha(dst / "SKILL.md"):
                same.append(name)
            else:
                # keep the global copy aside, then take the Hermes version
                shutil.rmtree(dst)
                shutil.copytree(src, dst)
                updated.append(name)
        except Exception as e:
            errs.append(f"{name}: {e}")
    print(f"\n[+] added   ({len(added)}): {', '.join(added) or '-'}")
    print(f"[+] updated ({len(updated)}): {', '.join(updated) or '-'}")
    print(f"[=] identical ({len(same)}): {', '.join(same) or '-'}")
    if errs:
        print(f"[!] errors  ({len(errs)}):")
        for e in errs:
            print("    ", e)

    print("\n=== verification (globs, not assumptions) ===")
    for pat in PATTERNS:
        print(f"  global {pat:12s}: {len(list(GLOBAL.glob(pat)))}   hermes: {len(list(HERMES.rglob(pat)))} dirs")
    for probe in ("ctf-forensics-sealed-record-chain", "ctf-public-solve-retrieval",
                  "ctf-web-blind-sqli-state-oracle", "security-agent-delegation"):
        p = GLOBAL / probe / "SKILL.md"
        print(f"  {probe:38s} {'PRESENT' if p.exists() else 'MISSING'} "
              f"{sha(p)[:12] if p.exists() else ''}  sha-ok={p.exists() and sha(p)==sha(HERMES.rglob(probe).__next__()/'SKILL.md')}")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
