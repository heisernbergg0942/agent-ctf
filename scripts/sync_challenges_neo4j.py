#!/usr/bin/env python3
"""Sync solved challenges from CHALLENGES.md into the Neo4j knowledge graph.

Idempotent: only NEW (challenge_id, flag) pairs are pushed; state is kept in
scripts/.neo4j-sync.json next to this file. Safe to run repeatedly.

Run inside the ctf-platform-fastapi container (mounts CTF-SanBox at /workspace):
    docker exec -e PYTHONPATH=/app ctf-platform-fastapi-1 python /workspace/scripts/sync_challenges_neo4j.py

PYTHONPATH=/app is required: the script imports `agent.core` from the container's /app, and Python
puts the script's own directory (not the cwd) first on sys.path, so `docker exec -w /app` alone
still raises ModuleNotFoundError.
Rows whose challenge name already exists in the graph under a different id are skipped by design,
so a hand-written node (e.g. FLAG_YARD/League-Lorem-Legends) must be mirrored into the state file
here if the "total tracked" counter should include it.
"""
import json, re, sys, time
from pathlib import Path

ROOT = Path("/workspace")          # CTF-SanBox mount inside the container
LEDGER = ROOT / "CHALLENGES.md"
STATE = Path(__file__).with_name(".neo4j-sync.json")

FLAG_RE = re.compile(r"([A-Za-z][A-Za-z0-9_]*\{[^}\n]{4,}\})")
PATH_RE = re.compile(r"`([^`]+)`")
CATS = ("forensics", "reverse", "crypto", "pwn", "web", "osint", "stego",
        "misc", "team_work", "re")


def norm_cat(s: str) -> str:
    t = (s or "").strip().lower().replace(" ", "_")
    if t in CATS:
        return t
    # compound cells like "RE/Forensics (FSK ...)" -> first known category
    if "/" in t:
        for c in CATS:
            if c in t:
                return c
    return ""


def parse_ledger():
    """Yield (competition, name, category, path, flag, note) for every solved row."""
    text = LEDGER.read_text(encoding="utf-8")
    comp = "MISC"
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("## "):
            comp = line[3:].strip()
            continue
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3:
            continue
        joined = " ".join(cells)
        # Never harvest a flag from prose: skip rows that declare themselves unsolved.
        if re.search(r"\bpending\b|no flag claimed|not solved|unsolved|partial", joined, re.I):
            continue
        mf = FLAG_RE.search(joined)
        if not mf:
            continue  # not a solved row
        flag = mf.group(1)
        # path: prefer a genuine path-shaped cell. The naive "first cell containing /"
        # heuristic picks description cells such as "Forensics / Crypto", which then
        # becomes the challenge id and makes the row unmatchable on later syncs.
        def _clean(cell: str) -> str:
            return cell.strip().strip("`").strip()

        comp_tok = (comp.split("-")[0].split()[0].lower() if comp else "")
        path, fallback = "", ""
        for c in cells:
            c3 = _clean(c)
            if not c3 or c3 == flag or "/" not in c3 or len(c3) > 160:
                continue
            if " / " in c3 or c3.endswith(")") or " " in c3.split("/")[0]:
                continue  # description cell, not a path
            if not fallback:
                fallback = c3
            if comp_tok and c3.lower().startswith(comp_tok):
                path = c3
                break
        path = (path or fallback).rstrip("/")
        # name: first non-number, non-path, non-flag cell
        name = ""
        for c in cells:
            c2 = c.split("`")[0].strip()
            if not c2 or c2.isdigit() or c2 == flag or c2 == path:
                continue
            name = c2
            break
        if not name:
            continue
        category = ""
        for c in cells:
            category = norm_cat(c)
            if category:
                break
        note = re.sub(FLAG_RE, "", joined).strip(" |").strip()
        yield comp, name, category, path or name, flag, note


def main():
    if not LEDGER.exists():
        print("NO LEDGER at", LEDGER)
        sys.exit(1)
    from agent.core import CTFKnowledgeGraph  # inside container

    state = json.loads(STATE.read_text()) if STATE.exists() else {"pushed": {}}
    pushed = state.setdefault("pushed", {})

    kg = CTFKnowledgeGraph()
    kg.ensure_schema()
    new_count = 0
    seen_cids = set()
    for comp, name, category, path, flag, note in parse_ledger():
        cid = path
        # disambiguate rows sharing the same path cell (e.g. same dir, many challenges)
        if cid in seen_cids:
            cid = f"{cid}/{name}"
        seen_cids.add(cid)
        prev = pushed.get(cid)
        if prev and prev.get("flag") == flag and prev.get("category") == category:
            continue  # already synced this run
        # already tracked in the graph under any id (same name + competition)?
        dup = kg._run(
            "MATCH (c:Challenge) WHERE c.name = $name AND c.competition = $comp "
            "RETURN c.id AS id LIMIT 1",
            {"name": name, "comp": comp})
        now = int(time.time() * 1000)
        if dup and dup[0]["id"] != cid:
            # Already present under another id — typically a stale node written by an
            # older sync that never carried a flag. Skipping forever means the ledger
            # row can never repair the graph (it stays flagless and invisible to the
            # learning engine), so backfill it instead.
            stale = dup[0]["id"]
            if prev and prev.get("flag") == flag and prev.get("category") == category:
                continue
            try:
                kg._run(
                    "MATCH (c:Challenge {id:$id}) "
                    "SET c.flag=$flag, c.verified=true, c.solved=true, "
                    "c.category=$cat, c.status='verified solved', "
                    "c.status_clean='verified solved', c.updated_ts=$ts",
                    {"id": stale, "flag": flag, "cat": category, "ts": now})
                kg.add_flag(flag, challenge_id=stale, verified=True)
            except Exception as exc:  # noqa: BLE001
                print(f"  FAIL backfill {stale}: {type(exc).__name__}: {exc}")
                continue
            pushed[stale] = {"flag": flag, "category": category,
                             "ts": now, "competition": comp}
            new_count += 1
            print(f"  ~ {comp}/{category} {name} -> {flag}  (backfill {stale})")
            continue
        try:
            kg.add_challenge(cid, name, cid, category, comp, "", "", note,
                             "", None)
            kg.add_flag(flag, challenge_id=cid, verified=True)
            # add_challenge() has no flag parameter, so the Challenge node itself stays
            # flagless unless we set it here; /api/challenges reads c.flag.
            kg._run(
                "MATCH (c:Challenge {id:$id}) "
                "SET c.flag=$flag, c.verified=true, c.solved=true, c.updated_ts=$ts",
                {"id": cid, "flag": flag, "ts": now})
        except Exception as exc:  # noqa: BLE001
            print(f"  FAIL {cid}: {type(exc).__name__}: {exc}")
            continue
        pushed[cid] = {"flag": flag, "category": category,
                       "ts": int(time.time() * 1000), "competition": comp}
        new_count += 1
        print(f"  + {comp}/{category} {name} -> {flag}")
    kg.close()
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1))
    print(f"DONE: {new_count} new challenge(s) pushed; total tracked: {len(pushed)}")


if __name__ == "__main__":
    main()