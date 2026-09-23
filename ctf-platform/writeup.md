# CTF Platform — Advanced & Learning Module Implementation

## Category
Platform code (misc / engineering task, no CTF flag)

## Summary
Implemented 7 complete modules for the Neo4j/LLM CTF solver platform per
`CONTRACTS.md`: pure-Python node2vec graph embeddings, GDS analytics with
fallbacks, an ATT&CK-flavoured exploit chain state machine, privilege
escalation path finding with the exact spec probability table, the learning
engine consuming `SandboxScanner.scan()` output, and the plugin base +
real nmap plugin.

## Steps
1. Read CONTRACTS.md (§agent/advanced/*, §ml/embeddings, §learning/*),
   types.py, core.py, cve_correlator.py (style precedent), sandbox_scanner.py.
2. `agent/ml/embeddings.py` — `GraphEmbeddingEngine`: node2vec dim 64 / walk
   10 / 20 walks / window 5 / p=1.0 q=0.5 / skip-gram 5 negatives /
   P∝count^0.75 / SGD lr .025 decay .95 / 5 epochs, stdlib-only; train(),
   embedding(), cosine_similarity(), find_similar_nodes(),
   predict_next_target(), cluster() k-means, JSON save/load. Neo4j touched
   only inside train() (lazy driver or kg.run_cypher) — importable with no DB.
3. `agent/advanced/gds_engine.py` — `GDSAnalysisEngine`: pagerank,
   betweenness, communities, anomalies (deg > mean+2σ), similar_hosts
   (Jaccard), k_shortest_paths (GDS yens → in-memory Yen+Dijkstra fallback,
   severity weights 1/2/3/10), full_analysis. GDS detected once via
   `CALL gds.version()`; deterministic projection name; warns once on fallback.
4. `agent/advanced/exploit_chain.py` — `ChainStep`/`ExploitChain` dataclasses
   (ChainState reused from agent.types), `ExploitChainingEngine`:
   build_chain_from_path, build_privesc_chain, build_lateral_chain,
   execute_chain (precondition/postcondition dry-run model, remaining steps
   BLOCKED on failure), rollback_chain, save_chain (ExploitChain/ChainStep +
   ACHIEVES edges), list_chains.
5. `agent/advanced/privesc_pathfinder.py` — `PrivescPathfinder` with the exact
   spec probability table (suid .7 … golden_ticket .95); paths_for_host
   (product scoring, sorted desc, bootstrap templates when graph empty),
   recommend, domain_admin_path, report.
6. `agent/learning/learning_engine.py` — `CTFLearningEngine.ingest()` consumes
   scanner fields; Challenge/Technique/Tool nodes, USES_TECHNIQUE/USES_TOOL,
   OFTEN_USED_WITH weight increments; find_similar_past_challenges,
   technique/tool_recommendations, get_solving_playbook (markdown),
   category_mastery, record_solve_outcome, export_learning_model, stats.
7. `agent/plugins/base.py` + `agent/plugins/nmap_plugin.py` — abstract
   CTFPlugin (run/scan hooks, availability check with remediation RuntimeError)
   + PluginRegistry (register/get/list); NmapPlugin runs `nmap -sV -oX`
   via subprocess (no shell), parses XML, pushes Host/Service into kg.
8. Verified: `python3 -m py_compile` clean on all 7 files; functional smoke
   tests of embeddings (train/cluster/save/load/predict), chain
   execute/rollback, privesc bootstrap, learning ingest with stub driver,
   and nmap RuntimeError path.

## Flag
N/A (platform code, not a CTF challenge)

---

# Addendum 2026-09-15 — Operator Chat, Mid-Run Steering & Config Panel

## Summary
Added dashboard capabilities missing vs reference platforms (e.g.
StrikeAgent_AtkBrain-Flash): **operator chat with mid-run steering**
(`POST /api/runs/{id}/message`) and a **config editor** for LLM providers +
category routing (`/api/config/routing`). Also fixed a pre-existing platform
bug: the WebSocket live pipe was dead for cross-process events because the
Redis consumer (`EventBus.listen_forever`) was never started.

## Operator chat / mid-run steering
- `agent/core.py` — `set_advisor_message`, `pop_advisor_message` (single-slot
  steering parked on the SandboxRun node, same cooperative pattern as
  pause/resume), `add_chat_message`, `get_chat_messages` (`ChatMessage` nodes +
  `HAS_MESSAGE` edge, ordered by ts).
- `agent/mcp_agent_loop.py` — in `_iterate`, at the top of every iteration the
  loop pops a pending advisor message, appends it to the model history as a
  high-priority `[OPERATOR STEERING]` user message, records a system
  `ChatMessage` ack, publishes a `run_chat` event, and logs a `steer` stage
  trace. Runs that haven't started pick it up on iteration 0.
- `platformapi/runs_api.py` — `POST /api/runs/{run_id}/message` (appends
  transcript + parks steering + publishes `run_chat` to room `global`),
  `GET /api/runs/{run_id}/messages` (ordered transcript).

## Config panel
- `platformapi/config_api.py` — `GET/PUT /api/config/routing` (validate +
  persist; candidates prefer the writable `/workspace/...` path over the baked
  read-only `/app/config`), `POST /api/config/routing/reload` (re-read; note:
  per-job CategoryRouter means new runs pick edits up immediately),
  `GET /api/config/runtime` (provider key presence).
- Semantics: `max_tokens: 0` = unlimited (the shipped hermes route uses it).
- docker-compose `ROUTING_CONFIG` re-pointed to the workspace mirror so edits
  survive rebuilds.

## Fix: WebSocket live pipe (pre-existing bug)
- `platformapi/main.py` lifespan starts a per-worker daemon thread running
  `bus.listen_forever(...)` with a 10s dedupe fingerprint (type+ts+payload) —
  previously `listen_forever` was defined but never called: events published by
  the rq worker or sibling uvicorn workers went to Redis and were never
  consumed, so the dashboard's live stream only saw same-process events.
- `platformapi/websocket/agent_stream.py` — added `run_chat` to EVENT_TYPES.
- `index.html` — WS connects with `room_id=global` (events fan to global; the
  old `dashboard` room received nothing). Verified: API-triggered `run_chat`
  and a raw Redis publish both arrive over WS, no duplicates.

## Frontend
- Nav: **Chat** (run picker + transcript + send box, live WS updates, Enter to
  send) and **Config** (providers table with key-presence dots, routable
  category matrix, circuit breaker, save/reload/add/delete; save skips routes
  that don't exist yet to avoid inventing config). `apiPut` helper added.

## Reproduce / verify
```bash
curl -s http://127.0.0.1:8001/api/config/routing | python3 -m json.tool
curl -s -X POST http://127.0.0.1:8001/api/runs/<run_id>/message \
  -H 'Content-Type: application/json' \
  -d '{"text":"steer: try the graph API","role":"human"}'
curl -s http://127.0.0.1:8001/api/runs/<run_id>/messages
```
Deployment note: containers are `read_only: true` — `docker cp` fails; land
changes via `docker compose build fastapi worker && docker compose up -d fastapi worker`.

## Addendum 2 — API key management (configure from the panel) + worker infra fixes

- **`PUT /api/config/keys`** — set/remove provider API keys from the dashboard.
  Persisted to the gitignored workspace keystore `ctf-platform/.runtime.env`
  (readable by worker uid 10001 via chmod 644; the fastapi process writes it as
  uid 1000). `GET /api/config/keys` reports set-ness + source (`env` beats
  `store`) and NEVER returns values.
- **Key resolution** — `agent/llm_router.py` `resolve_api_key()`: process env
  first, keystore second (mtime-cached). Every run's CategoryRouter picks up
  panel-set keys with NO container restart. Verified end-to-end: a key set via
  the API reached DeepSeek's live endpoint (server answered "api key ... invalid").
- **Worker fixes (pre-existing gaps, both needed for "config takes effect"):**
  - the worker service had NO workspace mount — with `ROUTING_CONFIG` moved to
    `/workspace`, every run would fail reading config. Added
    `volumes: - ..:/workspace:ro` to the worker.
  - the worker had no `wan` network — provider API calls died with DNS
    resolution failure. Added `wan` to the worker's networks (fastapi already
    had it).
- **Config view** gained an **API keys** panel (env var · state dot · masked
  input · save → next run). Save errors now surface the server's real
  validation message instead of a generic toast.