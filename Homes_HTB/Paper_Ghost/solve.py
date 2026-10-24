#!/usr/bin/env python3
"""Paper Ghost (Holmes CTF 2026, Sherlock 04) — Q9 developer credentials.

Reads System_Search_AutoSummary from the Windows Search index (Windows.edb)
for DIOGENES_26 documents; EXT-0419.pdf holds Tom Ainsworth's ticketing creds.

Deps : pip install dissect.esedb
Usage: python3 solve.py [path/to/Triage/C]
"""
import sys
from pathlib import Path

from dissect.esedb import EseDB


def dec(v):
    if v is None:
        return ""
    if isinstance(v, bytes):
        try:
            return v.decode("utf-16le", "ignore").rstrip("\x00")
        except Exception:
            return v.decode("latin1", "ignore")
    return str(v)


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "extracted/PaperGhost/Triage/C")
    edb = EseDB(open(root / "ProgramData/Microsoft/search/data/applications/windows/Windows.edb", "rb"))
    ps = edb.table("SystemIndex_PropertyStore")
    col = {c.name.split("-", 1)[-1]: c.name for c in ps.columns}

    creds = ""
    for r in ps.records():
        url = dec(r.get(col["System_ItemUrl"]))
        text = dec(r.get(col["System_Search_AutoSummary"]))
        if url and text and "DIOGENES_26" in url and "Password:" in text:
            user = text.split("Username:")[1].split()[0]
            pw = text.split("Password:")[1].split()[0]
            creds = f"{user}:{pw}"
            break

    if not creds:
        print("[-] credentials not found in System_Search_AutoSummary")
        sys.exit(1)
    print(f"[+] FLAG: {creds}")
    print(f"FINAL ANSWER: {creds}")


if __name__ == "__main__":
    main()
