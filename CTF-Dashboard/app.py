"""app.py — CTF-Dashboard: local web interface for the CTF-SanBox workspace.

Run:  python3 CTF-Dashboard/app.py
Open: http://127.0.0.1:7331

Localhost-only, no auth. All file access is confined to the workspace and
refuses secrets (.env*, *ovpn, id_rsa*, SECRETS_local_only.txt, .git/).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import select
import shlex
import signal
import subprocess
import threading
import time
import uuid
from collections import deque
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_from_directory
from werkzeug.utils import secure_filename

import scanner
import tracker

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = scanner.WORKSPACE
STATIC_DIR = BASE_DIR / "static"
DEFAULT_TIMEOUT = 300
MAX_FILE_SIZE = 2_000_000

DENY_NAMES = {
    ".env", "secrets_local_only.txt", "rockyou.txt", "license.dat",
}
DENY_SUFFIXES = {".ovpn", ".pem", ".key", ".p12", ".pfx", ".kdbx"}
DENY_PARTS = {".git", ".ssh", ".gnupg"}

FLAG_RE = re.compile(r"\b(MPTC|HTB|MetaCTF|picoCTF)\{[^\r\n{}]{1,200}\}", re.IGNORECASE)

app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="/static")


# ---------------------------------------------------------------- path safety

def safe_workspace_path(raw: str) -> Path | None:
    """Resolve raw (workspace-relative) path; None if outside or denied."""
    if not raw or "\x00" in raw:
        return None
    p = (WORKSPACE / raw).resolve()
    try:
        p.relative_to(WORKSPACE.resolve())
    except ValueError:
        return None
    parts_lower = {part.lower() for part in p.parts}
    if parts_lower & DENY_PARTS:
        return None
    name = p.name.lower()
    if name in DENY_NAMES or name.startswith(".env") or name.startswith("id_rsa"):
        return None
    if p.suffix.lower() in DENY_SUFFIXES:
        return None
    return p


# ---------------------------------------------------------------- jobs (runs)

class Job:
    def __init__(self, argv: list[str], cwd: Path, timeout: int):
        self.id = uuid.uuid4().hex[:12]
        self.argv = argv
        self.cwd = str(cwd.relative_to(WORKSPACE))
        self.lines: deque[str] = deque(maxlen=2000)
        self.done = False
        self.returncode: int | None = None
        self.started = time.time()
        self.finished: float | None = None
        self.flag: str | None = None
        self._cv = threading.Condition()
        self._proc: subprocess.Popen | None = None
        self._timeout = timeout

    def start(self) -> None:
        threading.Thread(target=self._run, daemon=True).start()

    def _emit(self, line: str) -> None:
        with self._cv:
            self.lines.append(line)
            if not self.flag:
                m = FLAG_RE.search(line)
                if m:
                    self.flag = m.group(0)
            self._cv.notify_all()

    def _run(self) -> None:
        try:
            self._proc = subprocess.Popen(
                self.argv,
                cwd=WORKSPACE / self.cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
                start_new_session=True,
            )
            assert self._proc.stdout is not None
            deadline = self.started + self._timeout
            while True:
                if time.time() > deadline:
                    self._emit(f"\n[dashboard] timeout after {self._timeout}s — killing")
                    self._kill()
                    break
                r, _, _ = select.select([self._proc.stdout], [], [], 0.25)
                if r:
                    chunk = self._proc.stdout.readline()
                    if chunk == "":
                        break
                    self._emit(chunk.rstrip("\n"))
                elif self._proc.poll() is not None:
                    break
            self.returncode = self._proc.poll()
            if self.returncode is None:
                self.returncode = self._proc.wait(timeout=5)
        except Exception as exc:  # noqa: BLE001 — report any failure into the stream
            self._emit(f"[dashboard] error: {exc}")
            self.returncode = -1
        finally:
            self.finished = time.time()
            with self._cv:
                self.done = True
                self._cv.notify_all()

    def _kill(self) -> None:
        if self._proc and self._proc.poll() is None:
            try:
                os.killpg(os.getpgid(self._proc.pid), signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    def kill(self) -> None:
        self._kill()
        self._emit("[dashboard] killed by user")

    def events(self):
        """SSE generator: replays buffered lines, then streams until done."""
        idx = 0
        while True:
            with self._cv:
                while idx >= len(self.lines) and not self.done:
                    self._cv.wait(timeout=1)
                batch = list(self.lines)[idx:]
                idx = len(self.lines)
                done = self.done
            for line in batch:
                yield f"data: {json.dumps({'line': line})}\n\n"
            if done:
                yield f"data: {json.dumps({'done': True, 'returncode': self.returncode, 'flag': self.flag})}\n\n"
                return


jobs: dict[str, Job] = {}
_jobs_lock = threading.Lock()


# ---------------------------------------------------------------- terminal

class Term:
    def __init__(self, cwd: Path):
        self.id = uuid.uuid4().hex[:12]
        self.cwd = str(cwd.relative_to(WORKSPACE))
        self.pid: int | None = None
        self.alive = True
        self._lock = threading.Lock()
        master, slave = os.openpty()
        self._mfd = master
        self.proc = subprocess.Popen(
            ["bash", "--noprofile", "--rcfile", "/dev/null", "-i"],
            cwd=cwd,
            stdin=slave,
            stdout=slave,
            stderr=slave,
            start_new_session=True,
            close_fds=True,
        )
        os.close(slave)
        self.pid = self.proc.pid

    def read(self) -> str:
        out = b""
        while True:
            r, _, _ = select.select([self._mfd], [], [], 0)
            if not r:
                break
            try:
                chunk = os.read(self._mfd, 65536)
            except OSError:
                break
            if not chunk:
                break
            out += chunk
            if len(out) > 256 * 1024:
                break
        if self.proc.poll() is not None:
            self.alive = False
        return out.decode(errors="replace")

    def write(self, data: str) -> None:
        with self._lock:
            os.write(self._mfd, data.encode())

    def close(self) -> None:
        if not self.alive:
            return
        self.alive = False
        try:
            os.killpg(os.getpgid(self.pid), signal.SIGHUP)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            os.close(self._mfd)
        except OSError:
            pass

    def to_dict(self) -> dict:
        return {"id": self.id, "cwd": self.cwd, "alive": self.alive, "pid": self.pid}


terms: dict[str, Term] = {}
_terms_lock = threading.Lock()


def _term_janitor() -> None:
    while True:
        time.sleep(30)
        with _terms_lock:
            dead = [tid for tid, t in terms.items() if not t.alive]
            for tid in dead:
                terms[tid].close()
                del terms[tid]


threading.Thread(target=_term_janitor, daemon=True).start()


# ---------------------------------------------------------------- overview

def build_overview() -> dict:
    challenges = scanner.scan()
    entries = tracker.all_entries()
    stats = {"total": len(challenges), "solved": 0, "in-progress": 0,
             "not-solved": 0, "decoy": 0, "flags": 0}
    per_comp: dict[str, dict] = {}
    for c in challenges:
        e = entries.get(c["path"], {})
        status = e.get("status") or ("solved" if c["flag"] else "not-solved")
        if status in stats:
            stats[status] += 1
        if e.get("flag") or c["flag"]:
            stats["flags"] += 1
        comp = per_comp.setdefault(c["competition"], {"total": 0, "solved": 0})
        comp["total"] += 1
        if status == "solved":
            comp["solved"] += 1
    recent = sorted(
        ({"path": p, **e} for p, e in entries.items() if e.get("updated")),
        key=lambda x: x["updated"], reverse=True,
    )[:10]
    return {"stats": stats, "per_competition": per_comp, "recent": recent}


# ---------------------------------------------------------------- routes

@app.route("/")
def index():
    return send_from_directory(STATIC_DIR, "index.html")


@app.route("/api/overview")
def api_overview():
    return jsonify(build_overview())


@app.route("/api/competitions", methods=["GET"])
def api_competitions():
    roots = scanner.competition_roots()
    present = [r for r in roots if (WORKSPACE / r).is_dir()]
    cats = {}
    try:
        data = json.loads(scanner.COMPETITIONS_CONFIG.read_text())
        cats = data.get("categories", {})
    except (OSError, json.JSONDecodeError):
        pass
    return jsonify([{"name": r, "categories": cats.get(r, [])} for r in present])


NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _.-]{0,60}$")


def _valid_name(name: str) -> bool:
    return bool(NAME_RE.fullmatch(name or "")) and ".." not in name


@app.route("/api/competitions", methods=["POST"])
def api_competitions_create():
    body = request.get_json(force=True, silent=True) or {}
    name = (body.get("name") or "").strip()
    categories = [str(c).strip() for c in body.get("categories", []) if str(c).strip()]
    if not _valid_name(name):
        return jsonify({"error": "invalid competition name"}), 400
    if any(not _valid_name(c) for c in categories):
        return jsonify({"error": "invalid category name"}), 400
    base = WORKSPACE / name
    if base.exists():
        return jsonify({"error": f"{name!r} already exists"}), 409
    if name in scanner.SKIP_DIRS or name.startswith("."):
        return jsonify({"error": "reserved name"}), 400
    base.mkdir(parents=False)
    for c in categories:
        (base / c).mkdir()
    scanner.add_competition(name, categories)
    return jsonify({"created": name, "categories": categories,
                    "path": str(base.relative_to(WORKSPACE))})


@app.route("/api/challenges", methods=["POST"])
def api_challenge_create():
    body = request.get_json(force=True, silent=True) or {}
    comp = (body.get("competition") or "").strip()
    cat = (body.get("category") or "").strip()
    name = (body.get("name") or "").strip()
    template = bool(body.get("template", True))
    if comp not in scanner.competition_roots():
        return jsonify({"error": "unknown competition"}), 400
    if not (WORKSPACE / comp).is_dir():
        return jsonify({"error": "competition dir missing"}), 400
    # name may be nested: "Chall/my-challenge" → Competition/Category/Chall/my-challenge
    segments = [s.strip() for s in name.split("/") if s.strip()]
    if not segments or len(segments) > 3:
        return jsonify({"error": "invalid name (1-3 path segments)"}), 400
    if any(not _valid_name(s) for s in segments) or (cat and not _valid_name(cat)):
        return jsonify({"error": "invalid name"}), 400
    leaf = segments[-1]
    d = WORKSPACE / comp / cat / Path(*segments) if cat else WORKSPACE / comp / Path(*segments)
    if d.exists():
        return jsonify({"error": f"{name!r} already exists"}), 409
    d.mkdir(parents=True)
    if template:
        (d / "solve.py").write_text(
            "#!/usr/bin/env python3\n"
            f'"""Solver for {leaf}."""\n\n\n'
            "def main():\n"
            "    pass\n\n\n"
            'if __name__ == "__main__":\n'
            "    main()\n")
        (d / "writeup.md").write_text(
            f"# {leaf}\n\n## Category\n{cat or 'Misc'}\n\n"
            "## Summary\n\n## Steps\n\n1. \n\n## Reproduce\n\n"
            "## Flag\n\n")
    return jsonify({"created": leaf, "path": str(d.relative_to(WORKSPACE))})


@app.route("/api/challenges")
def api_challenges():
    challenges = scanner.scan()
    entries = tracker.all_entries()
    out = []
    for c in challenges:
        e = entries.get(c["path"], {})
        c = dict(c)
        c["status"] = e.get("status") or ("solved" if c["flag"] else "not-solved")
        c["flag"] = e.get("flag") or c["flag"] or ""
        c["star"] = bool(e.get("star"))
        c["target"] = e.get("target", "")
        out.append(c)
    return jsonify(out)


@app.route("/api/tracker", methods=["GET", "PUT"])
def api_tracker():
    if request.method == "GET":
        return jsonify(tracker.all_entries())
    body = request.get_json(force=True, silent=True) or {}
    try:
        entry = tracker.put(
            body.get("path", ""),
            status=body.get("status", ""),
            flag=body.get("flag", ""),
            notes=body.get("notes", ""),
            star=body.get("star"),
            target=body.get("target", ""),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(entry)


@app.route("/api/tracker/<path:relpath>", methods=["GET", "PUT"])
def api_tracker_one(relpath):
    if request.method == "GET":
        return jsonify(tracker.get(relpath))
    body = request.get_json(force=True, silent=True) or {}
    try:
        entry = tracker.put(
            relpath,
            status=body.get("status", ""),
            flag=body.get("flag", ""),
            notes=body.get("notes", ""),
            star=body.get("star"),
            target=body.get("target", ""),
        )
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(entry)


@app.route("/api/challenge/<path:relpath>")
def api_challenge(relpath):
    d = safe_workspace_path(relpath)
    if d is None or not d.is_dir():
        return jsonify({"error": "not found"}), 404
    files = []
    try:
        for f in sorted(os.listdir(d)):
            p = d / f
            if p.is_file() and not f.startswith("."):
                files.append({"name": f, "size": p.stat().st_size,
                              "elf": _is_elf(p)})
    except OSError:
        pass
    solvers = [f for f in files if re.match(r"(?i)(solve|exploit).*\.py$", f["name"])]
    entry = tracker.get(relpath)
    writeup_excerpt = ""
    wu = d / "writeup.md"
    if wu.is_file() and wu.stat().st_size < MAX_FILE_SIZE:
        try:
            writeup_excerpt = wu.read_text(errors="ignore")[:4000]
        except OSError:
            pass
    return jsonify({
        "path": relpath,
        "files": files,
        "solvers": [s["name"] for s in solvers],
        "tracker": entry,
        "writeup_excerpt": writeup_excerpt,
    })


@app.route("/api/file", methods=["GET", "POST"])
def api_file():
    raw = request.args.get("path", "") if request.method == "GET" else (
        request.get_json(force=True, silent=True) or {}
    ).get("path", "")
    p = safe_workspace_path(raw)
    if p is None:
        return jsonify({"error": "path not allowed"}), 403
    if request.method == "GET":
        if not p.is_file() or p.stat().st_size > MAX_FILE_SIZE:
            return jsonify({"error": "not found or too large"}), 404
        try:
            content = p.read_text(errors="replace")
        except (OSError, UnicodeError):
            return jsonify({"error": "binary file"}), 415
        return jsonify({"path": raw, "content": content})
    body = request.get_json(force=True, silent=True) or {}
    if p.name != secure_filename(p.name):
        return jsonify({"error": "bad filename"}), 400
    content = body.get("content")
    if not isinstance(content, str) or len(content) > MAX_FILE_SIZE:
        return jsonify({"error": "bad content"}), 400
    try:
        p.write_text(content)
    except OSError as exc:
        return jsonify({"error": str(exc)}), 500
    return jsonify({"ok": True, "bytes": len(content)})


@app.route("/api/run", methods=["POST"])
def api_run():
    body = request.get_json(force=True, silent=True) or {}
    relpath = body.get("path", "")
    cwd = safe_workspace_path(relpath)
    if cwd is None or not cwd.is_dir():
        return jsonify({"error": "bad challenge path"}), 400

    if body.get("verify"):
        argv = ["bash", "verify.sh"]
        cwd = WORKSPACE
    else:
        solver = body.get("solver", "")
        if not re.fullmatch(r"(?i)[a-z0-9_.-]*\s*(solve|exploit)[a-z0-9_. -]*\.py", solver):
            return jsonify({"error": "bad solver name"}), 400
        script = cwd / solver
        if not script.is_file():
            return jsonify({"error": "solver not found"}), 404
        extra = body.get("args", "")
        argv = ["python3", script.name] + (shlex.split(extra) if extra else [])

    timeout = int(body.get("timeout", DEFAULT_TIMEOUT))
    timeout = max(5, min(timeout, 3600))
    job = Job(argv, cwd, timeout)
    with _jobs_lock:
        jobs[job.id] = job
    job.start()
    return jsonify({"job_id": job.id, "argv": argv, "cwd": job.cwd})


@app.route("/api/stream/<job_id>")
def api_stream(job_id):
    job = jobs.get(job_id)
    if job is None:
        return jsonify({"error": "no such job"}), 404
    return Response(
        job.events(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/api/kill/<job_id>", methods=["POST"])
def api_kill(job_id):
    job = jobs.get(job_id)
    if job is None:
        return jsonify({"error": "no such job"}), 404
    job.kill()
    return jsonify({"ok": True})


@app.route("/api/term/open", methods=["POST"])
def api_term_open():
    body = request.get_json(force=True, silent=True) or {}
    cwd = safe_workspace_path(body.get("path", ""))
    if cwd is None or not cwd.is_dir():
        return jsonify({"error": "bad path"}), 400
    with _terms_lock:
        if len(terms) >= 8:
            return jsonify({"error": "too many terminals"}), 429
        term = Term(cwd)
        terms[term.id] = term
    return jsonify(term.to_dict())


@app.route("/api/term/<tid>/read")
def api_term_read(tid):
    term = terms.get(tid)
    if term is None:
        return jsonify({"error": "no such terminal"}), 404
    return jsonify({"data": term.read(), "alive": term.alive})


@app.route("/api/term/<tid>/write", methods=["POST"])
def api_term_write(tid):
    term = terms.get(tid)
    if term is None:
        return jsonify({"error": "no such terminal"}), 404
    data = (request.get_json(force=True, silent=True) or {}).get("data", "")
    if not isinstance(data, str) or len(data) > 4096:
        return jsonify({"error": "bad data"}), 400
    term.write(data)
    return jsonify({"ok": True})


@app.route("/api/term/<tid>/close", methods=["POST"])
def api_term_close(tid):
    with _terms_lock:
        term = terms.pop(tid, None)
    if term is None:
        return jsonify({"error": "no such terminal"}), 404
    term.close()
    return jsonify({"ok": True})


# ---------------------------------------------------------------- new features

TEXT_EXTS = {".py", ".md", ".txt", ".c", ".h", ".cpp", ".js", ".json", ".yaml",
             ".yml", ".sh", ".sage", ".java", ".php", ".rb", ".go", ".rs", ".html",
             ".css", ".xml", ".cfg", ".ini", ".log", ".csv", ".asm"}


@app.route("/api/search")
def api_search():
    """Search file *contents* across the workspace. q = query string."""
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify({"error": "query too short (min 2 chars)"}), 400
    q_lower = q.lower()
    limit = min(int(request.args.get("limit", 50)), 200)
    results = []
    for root in scanner.competition_roots():
        base = WORKSPACE / root
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames
                           if d not in scanner.SKIP_DIRS and not d.startswith(".")]
            d = Path(dirpath)
            for fn in sorted(filenames):
                p = d / fn
                if p.suffix.lower() not in TEXT_EXTS:
                    continue
                try:
                    if p.stat().st_size > 500_000:
                        continue
                    text = p.read_text(errors="ignore")
                except OSError:
                    continue
                for i, line in enumerate(text.splitlines(), 1):
                    if q_lower in line.lower():
                        results.append({
                            "path": str(p.relative_to(WORKSPACE)),
                            "line": i,
                            "text": line.strip()[:300],
                        })
                        break  # one hit per file keeps results diverse
                if len(results) >= limit:
                    return jsonify(results)
    return jsonify(results)


@app.route("/api/export.csv")
def api_export_csv():
    """Download the tracker as CSV."""
    import csv
    import io as _io
    challenges = {c["path"]: c for c in scanner.scan()}
    buf = _io.StringIO()
    w = csv.writer(buf)
    w.writerow(["challenge", "competition", "category", "status", "flag",
                "star", "target", "notes", "updated"])
    for path, e in sorted(tracker.all_entries().items()):
        c = challenges.get(path, {})
        w.writerow([path, c.get("competition", ""), c.get("category", ""),
                    e.get("status", ""), e.get("flag", ""),
                    "★" if e.get("star") else "", e.get("target", ""),
                    (e.get("notes") or "").replace("\n", " "),
                    e.get("updated", "")])
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=ctf-tracker.csv"},
    )


@app.route("/api/challenge/<path:relpath>/delete", methods=["POST"])
def api_challenge_delete(relpath):
    """Move a challenge directory to .ctf-trash/ (recoverable delete)."""
    d = safe_workspace_path(relpath)
    if d is None or not d.is_dir():
        return jsonify({"error": "not found"}), 404
    rel = Path(relpath)
    if len(rel.parts) < 2:
        return jsonify({"error": "refusing to delete a competition root"}), 400
    trash = WORKSPACE / ".ctf-trash"
    trash.mkdir(exist_ok=True)
    dest = trash / f"{int(time.time())}-{rel.name}"
    try:
        shutil_move(str(d), str(dest))
    except OSError as exc:
        return jsonify({"error": str(exc)}), 500
    # drop tracker entry so it doesn't linger
    with tracker._lock:
        data = tracker._load()
        if relpath in data:
            del data[relpath]
            tracker._save(data)
    return jsonify({"ok": True, "trashed_to": str(dest.relative_to(WORKSPACE))})


def shutil_move(src: str, dst: str) -> None:
    import shutil
    shutil.move(src, dst)


@app.route("/api/upload", methods=["POST"])
def api_upload():
    """Upload a file into a challenge directory."""
    relpath = request.args.get("path", "")
    d = safe_workspace_path(relpath)
    if d is None or not d.is_dir():
        return jsonify({"error": "bad path"}), 400
    f = request.files.get("file")
    if f is None or not f.filename:
        return jsonify({"error": "no file"}), 400
    name = secure_filename(f.filename)
    if not name or name in DENY_NAMES:
        return jsonify({"error": "bad filename"}), 400
    dest = d / name
    if dest.exists():
        return jsonify({"error": f"{name} already exists"}), 409
    f.save(dest)
    return jsonify({"ok": True, "name": name, "size": dest.stat().st_size})


def _is_elf(p: Path) -> bool:
    try:
        with p.open("rb") as fh:
            return fh.read(4) == b"\x7fELF"
    except OSError:
        return False


@app.route("/api/checksec", methods=["POST"])
def api_checksec():
    """Run pwntools checksec on a binary file in the workspace."""
    body = request.get_json(force=True, silent=True) or {}
    p = safe_workspace_path(body.get("path", ""))
    if p is None or not p.is_file():
        return jsonify({"error": "file not found"}), 404
    if not _is_elf(p):
        return jsonify({"error": "not an ELF binary"}), 400
    script = (
        "import sys, json;"
        "from pwn import context; context.log_level='error';"
        "from pwnlib.elf.elf import ELF;"
        "e=ELF(sys.argv[1], checksec=False);"
        "print(json.dumps({'arch':e.arch,'bits':e.bits,'endian':e.endian,"
        "'pie':e.pie,'nx':e.nx,'canary':e.canary,'relro':e.relro,"
        "'fortify':e.fortify,'rpath':e.rpath!='','runpath':e.runpath!=''}))"
    )
    try:
        out = subprocess.run(
            ["python3", "-c", script, str(p)],
            capture_output=True, text=True, timeout=60,
        )
        if out.returncode != 0:
            return jsonify({"error": out.stderr.strip()[:300] or "checksec failed"}), 500
        return jsonify(json.loads(out.stdout.strip().splitlines()[-1]))
    except subprocess.TimeoutExpired:
        return jsonify({"error": "checksec timed out"}), 500


def main() -> None:
    ap = argparse.ArgumentParser(description="CTF-Dashboard")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7331)
    args = ap.parse_args()

    challenges = scanner.scan()
    added = tracker.seed_from_scan(challenges)
    print(f"[dashboard] indexed {len(challenges)} challenges, "
          f"{added} new tracker entries")
    print(f"[dashboard] open http://{args.host}:{args.port}")
    app.run(host=args.host, port=args.port, threaded=True)


if __name__ == "__main__":
    main()
