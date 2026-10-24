#!/usr/bin/env python3
"""Populate the ctf-platform Neo4j learning graph from the repo's own solved-challenge records.

Sources (in priority order per challenge):
  1. .opencode/skills/solved-challenges-memory/SKILL.md   -- the ledger: name | category | status | flag -> win techniques `A + B`
  2. CHALLENGES.md                                        -- the index table: | Name | Category | `path` | description |
Both are merged per challenge name; the richer record wins field by field.

Graph written (all MERGE, so re-running is safe):
  (:Challenge {name, category, competition, status, solved, verified, flag, source, detail})
  (:Flag {value, verified, competition})          -[:YIELDS_FLAG]-
  (:Technique {name})                             -[:USES_TECHNIQUE]-
  (:Tool {name})                                  -[:USES_TOOL]-
  (:Category {name})                              -[:IN_CATEGORY]-
  (:Technique)-[:OFTEN_USED_WITH {count}]-(:Technique)   <- co-occurrence, for agent retrieval

Duplicate Challenge nodes with the same name are merged with APOC (properties combined,
relationships kept) before writing, so the graph converges instead of growing stubs.

Usage:
  python3 scripts/populate_learning_graph.py --dry-run     # parse + report, touch nothing
  python3 scripts/populate_learning_graph.py               # write to Neo4j (bolt://localhost:7687)
"""
import argparse
import glob
import os
import re
import subprocess
import sys
from collections import defaultdict, Counter

ROOT = "/home/kali/Documents/CTF-SanBox"
LEDGER = f"{ROOT}/.opencode/skills/solved-challenges-memory/SKILL.md"
INDEX = f"{ROOT}/CHALLENGES.md"

FLAG_RE = re.compile(r"\b(FlagY|MPTC|HTB|MetaCTF|picoCTF|vLAB|flag)\{([^}]{1,200})\}")
TECH_RE = re.compile(r"win techniques?\s+((?:`[A-Za-z0-9_]+`(?:\s*\+\s*)?)+)")
BACKTICK_RE = re.compile(r"`([A-Za-z0-9_]+)`")

COMPETITION = {"FlagY": "FlagYard", "MPTC": "CNCC", "HTB": "HTB", "MetaCTF": "MetaCTF",
               "picoCTF": "PicoCTF", "vLAB": "vLAB", "flag": "generic"}

CATEGORY_MAP = {
    "web": "web", "crypto": "crypto", "cryptography": "crypto", "forensics": "forensics",
    "forensice": "forensics", "pwn": "pwn", "binary": "pwn", "reverse": "reverse",
    "reverseenginner": "reverse", "reversing": "reverse", "osint": "osint", "misc": "misc",
    "team_work": "misc", "stego": "stego", "steganography": "stego", "hardware": "hardware",
    "malware": "malware", "network": "network", "cloud": "cloud", "mobile": "mobile",
}

TOOL_VOCAB = {
    "sage": "SageMath", "sagecell": "SageMath", "small_roots": "SageMath",
    "fpylll": "fpylll", "lll": "LLL", "flint": "python-flint", "pari": "PARI/GP", "gmp": "GMP",
    "pwntools": "pwntools", "z3": "z3", "angr": "angr", "ghidra": "Ghidra", "radare": "radare2",
    "objdump": "objdump", "tshark": "tshark", "wireshark": "Wireshark", "scapy": "scapy",
    "volatility": "Volatility", "binwalk": "binwalk", "exiftool": "exiftool", "zsteg": "zsteg",
    "steghide": "steghide", "pngcheck": "pngcheck", "stegsolve": "StegSolve", "hashcat": "hashcat",
    "john": "John the Ripper", "sqlmap": "sqlmap", "ffuf": "ffuf", "nmap": "nmap", "curl": "curl",
    "requests": "python-requests", "pycryptodome": "pycryptodome", "sympy": "sympy",
    "cryptography": "pyca/cryptography", "docker": "docker", "socat": "socat", "nc": "netcat",
    "openssl": "openssl", "randcrack": "randcrack", "sleuthkit": "Sleuth Kit", "fls": "Sleuth Kit",
    "mmls": "Sleuth Kit", "photorec": "photorec", "samtools": "samtools", "adb": "adb",
    "frida": "Frida", "dotnet": "dotnet", "ilspy": "ILSpy", "jadx": "jadx", "apktool": "apktool",
    "mmap": "Sleuth Kit", "evtx": "python-evtx", "regripper": "RegRipper", "cyberchef": "CyberChef",
    "uv": "uv", "rootlesskit": "rootlesskit", "vpn": "OpenVPN", "gnupg": "GnuPG", "gpg": "GnuPG",
    "bruteforce": "custom brute force", "mathematica": "Mathematica", "coppersmith": "Coppersmith (custom)",
}


def slug_category(raw):
    """First word only: "Web (Flask + SQLite)" -> web."""
    first = re.split(r"[^A-Za-z_]", (raw or "").strip())[0].lower()
    return CATEGORY_MAP.get(first, first or "unknown")


def parse_ledger(path):
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        if not line.startswith("- **") or " | " not in line:
            continue
        parts = [p.strip() for p in line[2:].split("|")]
        if len(parts) < 4:
            continue
        name = parts[0].strip("* ").strip()
        cat = slug_category(parts[1])
        status = parts[2]
        body = " | ".join(parts[3:])
        if not name or name.lower() in ("verified", "remote"):
            continue
        flags = [f"{m.group(1)}{{{m.group(2)}}}" for m in FLAG_RE.finditer(body)]
        flags = [f for f in flags if "..." not in f]
        techs = []
        for m in TECH_RE.finditer(body):
            techs += BACKTICK_RE.findall(m.group(1))
        tools = sorted({v for k, v in TOOL_VOCAB.items() if re.search(rf"\b{re.escape(k)}", body, re.I)})
        status_words = re.sub(r"\s+", " ", status.replace("*", "").replace("`", "")).strip().lower()[:60]
        out[name] = {
            "name": name, "category": cat, "status": status_words[:120],
            "solved": bool(flags) or "solved" in status_words or "verif" in status_words,
            "verified": "verif" in status_words,
            "status_clean": ("verified solved" if "verif" in status_words else
                             ("solved" if "solved" in status_words else status_words[:40])),
            "flag": flags[0] if flags else None,
            "flags": flags, "techniques": sorted(set(techs)), "tools": tools,
            "detail": re.sub(r"\s+", " ", body)[:1500],
            "source": None, "competition": COMPETITION.get(flags[0].split("{")[0], None) if flags else None,
            "from": "ledger",
        }
    return out


def parse_index(path):
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8", errors="replace"):
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("Challenge", "---") or set(cells[0]) <= set("-: "):
            continue
        name = cells[0].strip("* ")
        cat = slug_category(cells[1])
        src = cells[2].strip("`") if len(cells) > 2 else None
        body = " | ".join(cells[3:])
        flags = [f"{m.group(1)}{{{m.group(2)}}}" for m in FLAG_RE.finditer(body)]
        flags = [f for f in flags if "..." not in f]
        techs = []
        for m in TECH_RE.finditer(body):
            techs += BACKTICK_RE.findall(m.group(1))
        if not techs:                      # index rows also backtick technique names inline
            techs = [t for t in BACKTICK_RE.findall(body) if re.match(r"^[A-Z][A-Za-z0-9]{6,}$", t)]
        tools = sorted({v for k, v in TOOL_VOCAB.items() if re.search(rf"\b{re.escape(k)}", body, re.I)})
        # 3-cell rows are the index form: the file only indexes solved challenges
        solved = True if not body.strip() else ("verified" in body.lower() or "solved" in body.lower())
        out[name] = {
            "name": name, "category": cat, "status": ("verified solved" if "verified" in body.lower() else
                                                      ("solved" if solved else "unknown")),
            "status_clean": ("verified solved" if "verified" in body.lower() else "solved"),
            "solved": solved, "verified": "verified" in body.lower(),
            "flag": flags[0] if flags else None, "flags": flags,
            "techniques": sorted(set(techs)), "tools": tools,
            "detail": re.sub(r"\s+", " ", body)[:1500],
            "source": src, "competition": COMPETITION.get(flags[0].split("{")[0], None) if flags else None,
            "from": "index",
        }
    return out


TECH_TOKEN = re.compile(r"\b([A-Z][a-z]+(?:[A-Z][a-z0-9]+){1,4})\b")
BLACKLIST = set(TOOL_VOCAB.values()) | {
    "FlagYard", "Technique", "Techniques", "SageMath", "Coppersmith", "Writeup", "Challenge",
    "Crypto", "Forensics", "KeyError", "ValueError", "Python", "Docker", "Ubuntu", "Kali",
}


def parse_records():
    """Per-challenge neo4j_record.cypher files: explicit Technique/Tool nodes (highest quality)."""
    out = {}
    for f in glob.glob(f"{ROOT}/**/neo4j_record.cypher", recursive=True):
        txt = open(f, encoding="utf-8", errors="replace").read()
        names = re.findall(r"MATCH \(c:Challenge \{name: '([^']+)'\}", txt)
        if not names:
            continue
        out[names[0]] = {
            "name": names[0],
            "techniques": sorted(set(re.findall(r"Technique \{name: '([^']+)'\}", txt))),
            "tools": sorted(set(re.findall(r"Tool \{name: '([^']+)'\}", txt))),
            "source": os.path.relpath(os.path.dirname(f), ROOT) + "/",
            "from": "record",
        }
    return out


def parse_writeups():
    """Technique names mentioned on 'technique'/'skill:' lines of the 143 writeups."""
    out = {}
    for f in glob.glob(f"{ROOT}/**/writeup.md", recursive=True):
        if "/.git/" in f:
            continue
        name = os.path.basename(os.path.dirname(f))
        techs, tools = set(), set()
        for line in open(f, encoding="utf-8", errors="replace"):
            low = line.lower()
            if "technique" in low or "skill:" in low:
                techs |= set(TECH_TOKEN.findall(line))
            tools |= {v for k, v in TOOL_VOCAB.items() if re.search(rf"(?<![A-Za-z]){re.escape(k)}(?![A-Za-z])", line, re.I)}
        techs = {t for t in techs if 9 <= len(t) <= 40 and t not in BLACKLIST}
        if techs or tools:
            out[name] = {"name": name, "techniques": sorted(techs), "tools": sorted(tools),
                         "source": os.path.relpath(os.path.dirname(f), ROOT) + "/", "from": "writeup"}
    return out


def merge(a, b):
    """Ledger record wins; index fills gaps."""
    out = dict(a)
    for k, v in b.items():
        if not out.get(k) and v:
            out[k] = v
    out["techniques"] = sorted(set(a.get("techniques", [])) | set(b.get("techniques", [])))
    out["tools"] = sorted(set(a.get("tools", [])) | set(b.get("tools", [])))
    out["flags"] = sorted(set(a.get("flags", [])) | set(b.get("flags", [])))
    out["source"] = a.get("source") or b.get("source")
    out["detail"] = (a.get("detail") or b.get("detail") or "")[:1500]
    for k in ("flag", "competition", "source", "category", "status", "status_clean", "detail"):
        out.setdefault(k, None)
    out["status"] = out.get("status_clean") or out.get("status")
    for k in ("flags", "techniques", "tools"):
        out.setdefault(k, [])
    out["solved"] = bool(out.get("solved"))
    out["verified"] = bool(out.get("verified"))
    return out


def build():
    led, idx = parse_ledger(LEDGER), parse_index(INDEX)
    recs = {}
    for name in set(led) | set(idx):
        recs[name] = merge(led.get(name, {}), idx.get(name, {}))
    # enrich from the per-challenge record files, then the writeups
    for src in (parse_records(), parse_writeups()):
        for name, extra in src.items():
            if name in recs:
                recs[name]["techniques"] = sorted(set(recs[name]["techniques"]) | set(extra["techniques"]))
                recs[name]["tools"] = sorted(set(recs[name]["tools"]) | set(extra["tools"]))
                recs[name]["source"] = recs[name].get("source") or extra.get("source")
                recs[name]["solved"] = True
            else:
                rec_verified = bool(extra.get("techniques")) and extra.get("from") == "record"
                base = {"name": name, "category": "unknown", "status": "solved", "status_clean": "solved",
                        "solved": True, "verified": rec_verified, "flag": None, "flags": [],
                        "competition": None,
                        "detail": "", "techniques": extra["techniques"], "tools": extra["tools"]}
                base["source"] = extra.get("source")
                base["from"] = extra.get("from", "record")
                recs[name] = merge(base, {})
    # derive category / competition from the source path when metadata is missing
    PATH_CAT = [(r"/Crypto/", "crypto"), (r"/Web/", "web"), (r"/Forensice?s?/", "forensics"),
                (r"/PWN/", "pwn"), (r"/ReverseEnginner/", "reverse"), (r"/Reverse Engineering/", "reverse"),
                (r"/ReveseEngineer/", "reverse"), (r"/OSINT/", "osint"), (r"/Team_Work/", "misc"),
                (r"/Hardware/", "hardware"), (r"/Stego/", "stego"), (r"/Misc/", "misc"),
                (r"HTB_CTF/", "htbmisc")]
    PATH_COMP = [(r"^HTB_CTF/", "HTB"), (r"^MetaCTF/", "MetaCTF"), (r"^PicoCTF/", "PicoCTF"),
                 (r"^FLAG_YARD/", "FlagYard"), (r"^(FirstRound|FinalRound)/", "CNCC"),
                 (r"^Test/", "practice"), (r"^vLAB/", "vLAB"), (r"^CTF_Training/", "training")]
    for r in recs.values():
        src = r.get("source") or ""
        if (not r.get("category") or r["category"] == "unknown") and src:
            for pat, cat in PATH_CAT:
                if re.search(pat, src, re.I):
                    r["category"] = cat
                    break
        if not r.get("competition") and src:
            for pat, comp in PATH_COMP:
                if re.search(pat, src):
                    r["competition"] = comp
                    break
    # enrich with the per-challenge record files (source dirs / competition)
    for f in glob.glob(f"{ROOT}/FLAG_YARD/*/neo4j_record.cypher"):
        d = os.path.dirname(f).split("/")[-1]
        for r in recs.values():
            if r["name"] and r["name"].lower().replace(" ", "") == d.lower().replace(" ", "").replace("'", ""):
                r["source"] = os.path.relpath(os.path.dirname(f), ROOT) + "/"
                r["competition"] = r.get("competition") or "FlagYard"
    return recs


def cypher_for(recs):
    """Yield (query, params) pairs, all MERGE-based."""
    q = 0
    for r in recs:
        if not r["solved"] and not r["techniques"]:
            continue
        q += 1
        yield ("""
MERGE (c:Challenge {name: $name})
SET c.category = coalesce($category, c.category),
    c.competition = coalesce($competition, c.competition),
    c.status = $status, c.solved = $solved, c.verified = $verified, c.status_clean = $status,
    c.flag = coalesce($flag, c.flag), c.source = coalesce($source, c.source),
    c.learning_detail = $detail, c.updated = timestamp()
WITH c
MERGE (cat:Category {name: $category}) MERGE (c)-[:IN_CATEGORY]->(cat)
""", r)
        if r["flag"]:
            yield ("""
MATCH (c:Challenge {name: $name})
MERGE (f:Flag {value: $flag})
SET f.verified = coalesce($verified, f.verified), f.competition = coalesce($competition, f.competition)
MERGE (c)-[:YIELDS_FLAG]->(f)
""", r)
        for t in r["techniques"]:
            yield ("""
MATCH (c:Challenge {name: $name})
MERGE (t:Technique {name: $t})
MERGE (c)-[:USES_TECHNIQUE]->(t)
""", {**r, "t": t})
        for tool in r["tools"]:
            yield ("""
MATCH (c:Challenge {name: $name})
MERGE (x:Tool {name: $tool})
MERGE (c)-[:USES_TOOL]->(x)
""", {**r, "tool": tool})


COOCCUR = """
MATCH (a:Technique)<-[:USES_TECHNIQUE]-(c:Challenge)-[:USES_TECHNIQUE]->(b:Technique)
WHERE a.name < b.name
WITH a, b, count(DISTINCT c) AS n
MERGE (a)-[r:OFTEN_USED_WITH]->(b)
SET r.count = n
RETURN count(r) AS cooccurrence_edges
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--uri", default="bolt://localhost:7687")
    args = ap.parse_args()

    recs = [r for r in build().values() if r["solved"] or r["techniques"]]
    print(f"[*] parsed {len(recs)} solved/technique-bearing challenges")
    print(f"    by source: {Counter(r['from'] for r in recs)}")
    print(f"    by category: {Counter(r['category'] for r in recs)}")
    print(f"    with flag: {sum(1 for r in recs if r.get('flag'))}   verified: {sum(1 for r in recs if r.get('verified'))}")
    techs = sorted({t for r in recs for t in r["techniques"]})
    tools = sorted({t for r in recs for t in r["tools"]})
    print(f"    unique techniques: {len(techs)}   unique tools: {len(tools)}")
    print(f"    sample techniques: {techs[:12]}")
    dups = [n for n, k in Counter(r["name"] for r in recs).items() if k > 1]
    if dups:
        print(f"[!] duplicate names inside the source set: {dups}")

    print(f"    statuses: {Counter(r.get('status') for r in recs)}")
    if args.dry_run:
        for r in recs[:6]:
            print(f"      {r['name'][:28]:30s} {str(r.get('status'))[:28]:30s} verified={r.get('verified')} techs={len(r['techniques'])}")
        print("[*] dry run: nothing written")
        return

    auth = subprocess.run(["docker", "exec", "ctf-platform-neo4j-1", "printenv", "NEO4J_AUTH"],
                          capture_output=True, text=True, check=True).stdout.strip()
    user, pw = auth.split("/", 1)
    from neo4j import GraphDatabase
    drv = GraphDatabase.driver(args.uri, auth=(user, pw))
    with drv.session() as s:
        before = {k: s.run(f"MATCH (n:{k}) RETURN count(n) AS n").single()["n"]
                  for k in ("Challenge", "Flag", "Technique", "Tool", "Category")}
        print(f"[*] before: {before}")

        # 1. converge duplicates for names we own (merge properties + relationships)
        merged = 0
        for name in {r["name"] for r in recs}:
            res = s.run("MATCH (c:Challenge {name:$name}) WITH collect(c) AS ns WHERE size(ns) > 1 "
                        "CALL apoc.refactor.mergeNodes(ns, {properties:'combine', mergeRels:true}) "
                        "YIELD node RETURN node.name AS n", name=name).single()
            if res:
                merged += 1
        print(f"[*] merged duplicate challenge nodes for {merged} name(s)")

        # 2. upsert everything
        written = 0
        for query, params in cypher_for(recs):
            s.run(query, **{k: v for k, v in params.items() if isinstance(v, (str, int, float, bool)) or v is None})
            written += 1
        print(f"[*] executed {written} MERGE statements")

        # 3. technique co-occurrence edges (the retrieval signal)
        co = s.run(COOCCUR).single()["cooccurrence_edges"]
        print(f"[*] OFTEN_USED_WITH edges: {co}")

        after = {k: s.run(f"MATCH (n:{k}) RETURN count(n) AS n").single()["n"]
                 for k in ("Challenge", "Flag", "Technique", "Tool", "Category")}
        print(f"[*] after:  {after}")
        print("[*] deltas: " + ", ".join(f"{k} {before[k]}->{after[k]}" for k in before))
    drv.close()


if __name__ == "__main__":
    main()
