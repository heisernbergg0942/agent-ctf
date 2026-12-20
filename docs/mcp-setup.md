# MCP server setup (this host: `tong` WSL2 + WSLg, Kali toolchain)

Config: `.opencode/opencode.json` → `mcp` block. MCP servers are spawned when an
OpenCode session starts, so **restart the session** after editing the config.
Check live status with:

```bash
opencode mcp list        # ✓ connected / ✗ failed / ○ disabled, per server
```

### Gotcha: `timeout` is in MILLISECONDS

The inherited config had `"timeout": 60` (neo4j) and `"timeout": 300`
(hexstrike, ghidra) — i.e. 60 ms and 300 ms. Every server spawned fine and
answered `initialize`, but OpenCode had already given up, so `opencode mcp list`
reported `failed: Request timed out` while the log showed the server's late
reply:

```
WARN mcp transport error server=ctf-neo4j error="Received a response for an
unknown message ID: {"jsonrpc":"2.0","id":0,"result":{"protocolVersion"...
WARN mcp connect failed server=ctf-neo4j status.error="Request timed out"
```

Fixed values: `ctf-neo4j 120000`, `hexstrike-ai 120000`, `ghidra-mcp 180000`
(ghidra starts a JVM + imports the binary). After that all three show
`✓ connected` and their tools appear in the session (config hot-reloads; a full
restart is still the safe move).

Probe any server without a client:

```bash
VENV=/home/tong/AI/hexstrike-ai/venv
$VENV/bin/python scripts/mcp_probe.py -- <server cmd...>   # initialize + tools/list
$VENV/bin/python scripts/mcp_call.py <tool> '{}' -- <server cmd...>  # one call
```

Verified 2026-10-25: `hexstrike-ai` 150 tools, `ghidra-mcp` 28–30 tools,
`ctf-neo4j` 5 tools (all `initialize` + `tools/list` clean).

## hexstrike-ai (port 8888)

MCP wrapper: `hexstrike_mcp.py --server http://127.0.0.1:8888`.
The HTTP backend must be running or every tool call fails:

```bash
bash /home/tong/AI/hexstrike-ai/hexstrike.sh start|stop|status|logs
```

Notes:
- Start it detached (`setsid nohup ... </dev/null >>logs/hexstrike.log 2>&1 &`)
  or `hexstrike.sh`; a foreground start dies with the spawning shell.
- `hexstrike.sh`'s `is_up()` uses `curl -m 10` — `/health` shells out
  `which <tool>` for ~100 tools and takes ~4 s, so shorter timeouts report the
  server as down (fixed 2026-10-25).
- `/health` reports `all_essential_tools_available: true` (nmap, gobuster, dirb,
  nikto, sqlmap, hydra, john, hashcat).

## GhidraMCP 2.0 (Ghidra 12.1.3 at /usr/share/ghidra)

- Extension jar: `~/.config/ghidra/ghidra_12.1.3_DEV/Extensions/Ghidra/GhidraMCP/`
  (release 2.0 ships a 12.1.4 build; `extension.properties` was pinned to
  `version=12.1.3` so Ghidra loads it — works, original kept as
  `extension.properties.orig-12.1.4`).
- Python bridge/headless package `ghidra_mcp 2.0.0` + `pyghidra 3.2.0` installed
  into `/home/tong/AI/hexstrike-ai/venv` (needs `mcp<2`, venv has 1.30.0).
- OpenCode entry runs `~/.local/bin/ghidra-mcp-wrapper`, which picks a mode:

| Mode | When | How |
|---|---|---|
| headless (autonomous) | `~/.config/ghidra-mcp/target` exists, or `$GHIDRA_MCP_BINARY` | `gmcp-target <binary>` then restart session; analysis cached in `~/ghidra-projects`, ~8 s first run, instant after |
| GUI bridge | no target | Ghidra GUI open with the plugin → HTTP backend on `127.0.0.1:8080` |

```bash
gmcp-target /path/to/binary     # set target for the next session
gmcp-target --show | --clear
gmcp /path/to/binary            # one-off headless stdio server on a binary
```

Headless notes:
- `GHIDRA_INSTALL_DIR=/usr/share/ghidra` (the wrapper exports it).
- `--extension-jar` is passed explicitly: headless mode only searches the Ghidra
  *installation's* `Ghidra/Extensions`, not the user settings dir.
- GUI mode here (`ghidraRun <dir> <project> -import <bin>`) is unusable in WSLg:
  the FrontEnd throws rendering `javax.help` "What's New" and no program opens —
  prefer headless.
- Ghidra is usable on the installed JDK 25 (Ghidra MCP jar loads, analysis fine).

## ctf-neo4j (port 8001 backend — MISSING)

`scripts/neo4j_mcp_server.py` is only a REST wrapper; it talks to
`$CTF_PLATFORM_URL` (default `http://127.0.0.1:8001`, e.g. `POST /api/cypher`).
That FastAPI service is **not in this repo** (only `ctf-platform/writeup.md`
describes it), and this WSL distro has no `docker` and no `neo4j` binary, so the
server connects but all 5 tools return connection errors. To fix: install Neo4j
(tarball into `~`) + write/obtain the `/api/cypher` facade, or point
`CTF_PLATFORM_URL` at a remote instance.

## x64dbg MCP (Windows side, port 9094) — CONNECTED

x64dbg is Windows-only, so the debugger runs on the Windows host and WSL reaches
it over the NAT gateway (`172.20.176.1`, *not* 127.0.0.1).

Installed 2026-10-25:
- x64dbg snapshot `2026.05.27` → `C:\Users\ADMIN\tools\x64dbg\release\`
- plugin `duty1g/x64dbg-mcp-server` v1.6 → its `dist/` contents copied into that
  root, giving `release/x64/plugins/x64dbg-MCP-Server.dp64` and the x32 twin
  (80 MCP tools: `GetDebugState`, `LoadBinary`, `SetBreakpoint`, `ReadMemory`,
  `Disassemble`, `FindPattern`, `DetectOEP`, `DumpModule`, …)
- `release/x64/mcp_config.json` → `{"IpAddress":"0.0.0.0","Port":9094,
  "AutoStart":true,"AuthToken":"…"}`. **Bind must be `0.0.0.0`** — the default
  `127.0.0.1` is unreachable from WSL. (No firewall rule was needed; inbound
  from the WSL vEthernet was already permitted.)
- Token lives at `~/.config/x64dbg-mcp/token` (chmod 600) and the config uses
  `"Authorization": "Bearer {file:/home/tong/.config/x64dbg-mcp/token}"`, so no
  secret is committed. OpenCode's `{file:...}` substitution is confirmed working.

Lifecycle — the server dies with x64dbg, so after a Windows reboot:

```bash
x64dbg-start           # launch x64dbg if needed, wait for :9094, report config drift
x64dbg-start status    # gateway / endpoint / token / port
x64dbg-start stop
```

Caveats:
- `IpAddress=0.0.0.0` exposes full debugger control (memory read/write) on the
  LAN, guarded only by the 32-hex bearer token over plain HTTP. Keep the token
  rotated (`Plugins > x64dbg-MCP Server > Configure… > Generate`) and don't do
  this on untrusted networks.
- The URL hardcodes the NAT gateway IP, which can change after a WSL restart.
  `x64dbg-start status` flags a mismatch; fix the `url` in
  `.opencode/opencode.json`. Setting `networkingMode=mirrored` in
  `C:\Users\ADMIN\.wslconfig` (then `wsl --shutdown`) would let you use
  `127.0.0.1` permanently, at the cost of a WSL restart.
- Verified end-to-end: `GetDebugState` → `NO_TARGET`; `LoadBinary
  …\loaddll.exe` → paused at `ntdll` system breakpoint (PID 7196);
  `StopDebug` → `NO_TARGET`.
