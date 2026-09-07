# CTF-Dashboard

A local web interface for managing the CTF-SanBox workspace: browse every
challenge, view/edit solver scripts and writeups, run solvers with live output,
track flags and status, and open a bash terminal inside any challenge directory.

## Run

Direct (no Docker):
```bash
python3 CTF-Dashboard/app.py
# open http://127.0.0.1:7331
```

Docker (recommended — solvers run isolated, with pwntools/pycryptodome preinstalled):
```bash
cd CTF-Dashboard
docker compose up -d --build   # http://127.0.0.1:7331
docker compose logs -f         # follow logs
docker compose down            # stop
```

The whole CTF-SanBox workspace is mounted at `/workspace` inside the container
(override with `CTF_WORKSPACE=/path/to/workspace docker compose up -d`), so
solver runs and edits affect your real files, and `.ctf-tracker.json` stays in
sync between host and container runs.

Docker caveats on this machine: the Docker daemon's DNS is broken (snap
install); if `docker compose build` fails to pull `python:3.12-slim`, side-load
it first: `python3 CTF-Dashboard/.tools/pull_image.py | docker load`.

No installation needed beyond Flask (already in the environment; `pip install flask`
otherwise). No build step, no database — the tracker is a plain JSON file.

## Features

- **Dashboard** — totals, solved/in-progress counts, flags captured, per-competition
  progress bars, recent tracker activity.
- **Challenge browser** — sidebar tree (competition → category → challenge) with
  search and filters for competition / category / status.
- **Files tab** — list challenge files; edit text files (`solve.py`, `writeup.md`, …)
  in a browser textarea.
- **Run solver tab** — pick a `solve*.py` / `exploit*.py`, add args, run it in the
  challenge directory with live streamed output (server-sent events). Detected flags
  are highlighted and can be saved to the tracker with one click. Also runs the
  repo-wide `./verify.sh` baseline.
- **Writeup tab** — renders `writeup.md` as HTML (headings, code blocks, lists,
  links, bold/italic) with an edit button.
- **Terminal tab** — interactive bash (PTY) in the challenge directory. Click the
  terminal pane to focus, then type. Arrow keys, Enter, Backspace, Tab work.
- **Notes tab** — per-challenge free-text notes, autosaved on demand.
- **New competition** (Dashboard) — type a name + comma-separated categories; the
  folder structure is created and the competition is registered for all future
  scans (persisted in `.ctf-competitions.json`).
- **New challenge** (Challenges page) — pick competition + category, type a name;
  creates the folder with starter `solve.py` and `writeup.md` templates and opens
  it. In Docker, files are created with your host user's ownership.

## How it works

- `scanner.py` — walks the competition roots (`FirstRound/`, `FinalRound/`,
  `MetaCTF/`, `PicoCTF/`, `HTB_CTF/`, `Test/`, `FLAG_YARD/`, `BlackHATCTF/`,
  `Web/`, `Crypto/`, `Forensice/`, `CTF_Challenges_Builder/`, `LAB/`) and treats a
  directory as a challenge when it contains `solve*.py` / `exploit*.py` /
  `writeup.md` / `flag.txt`. Flags are extracted from `flag.txt` / `writeup.md`
  using the known formats (`MPTC{...}`, `HTB{...}`, `MetaCTF{...}`, `picoCTF{...}`).
- `tracker.py` — stores per-challenge `{status, flag, notes, updated}` in
  `.ctf-tracker.json` at the repo root (gitignored — check before committing).
  On first start, entries are seeded from the scan: flag found → `solved`,
  otherwise `not-solved`. Existing entries are never overwritten by a rescan.
- `app.py` — Flask backend: REST API + SSE stream for job output + PTY manager
  for terminals.

## Security notes

- **Binds to 127.0.0.1 by default and has no authentication.** Only change
  `--host` if you understand the risk — anyone who can reach the port can run
  arbitrary commands as your user (that is what the Run and Terminal features do).
- All file access is confined to the workspace; paths containing `..`,
  `.git/`, `.env*`, `*.ovpn`, `*.pem`, `id_rsa*`, `SECRETS_local_only.txt`,
  `rockyou.txt`, etc. are refused.
- Solver runs and terminals are killed on timeout (default 300 s, configurable
  per run) and terminals are reaped by a janitor thread.

## Limitations

- Terminal uses JSON polling (~8 Hz): fine for interactive use, not for
  full-screen TUIs (no `less`/`vim` layouts, no resize support).
- File editor refuses files over 2 MB and binary files.
- The tracker file `.ctf-tracker.json` is local state; per AGENTS.md conventions,
  some `flag.txt` files are local Docker test data and may differ from real
  remote flags.
