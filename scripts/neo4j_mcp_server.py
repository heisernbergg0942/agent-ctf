#!/usr/bin/env python3
"""Stdio MCP server exposing the ctf-platform Neo4j knowledge graph
(FastAPI :8001) to any MCP-capable agent (Codex, OpenCode, Hermes, ...).

Wraps the already-working REST endpoints instead of talking Bolt directly,
so it works from the host even though the graph itself is docker-internal.
No new deps beyond the system `mcp` package + `requests` (both present).

Run manually to smoke-test:
    python3 scripts/neo4j_mcp_server.py

Register with an MCP client as a stdio server:
    command: python3
    args: ["/home/kali/Documents/CTF-SanBox/scripts/neo4j_mcp_server.py"]
"""
import json
import os
import sys

import requests
from mcp.server.fastmcp import FastMCP

BASE_URL = os.environ.get("CTF_PLATFORM_URL", "http://127.0.0.1:8001")
TIMEOUT = 30

mcp = FastMCP("ctf-platform-neo4j")


def _get(path, params=None):
    r = requests.get(f"{BASE_URL}{path}", params=params, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


def _post(path, payload):
    r = requests.post(f"{BASE_URL}{path}", json=payload, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()


@mcp.tool()
def cypher_query(query: str, params: dict | None = None) -> str:
    """Run a read/write Cypher query against the CTF knowledge graph.

    The graph holds Challenge, Flag, Host, Service, WebApp, Credential,
    Vulnerability nodes from every competition solved in this workspace.
    Example: "MATCH (c:Challenge)-[:YIELDS_FLAG]->(f:Flag) WHERE c.category='crypto' RETURN c.title, f.value LIMIT 10"
    """
    try:
        result = _post("/api/cypher", {"query": query, "params": params or {}})
        return json.dumps(result, indent=2)
    except requests.HTTPError as e:
        return f"ERROR {e.response.status_code}: {e.response.text}"
    except Exception as e:
        return f"ERROR: {e}"


@mcp.tool()
def list_challenges(category: str | None = None, solved_only: bool = False) -> str:
    """List challenges recorded in the graph, optionally filtered by category
    (crypto/pwn/web/reverse/forensics/osint/misc) or solved status."""
    try:
        data = _get("/api/challenges")
        rows = data.get("challenges", data if isinstance(data, list) else [])
        if category:
            rows = [r for r in rows if (r.get("props", r)).get("category") == category]
        if solved_only:
            rows = [r for r in rows if (r.get("props", r)).get("solved")]
        return json.dumps(rows, indent=2)
    except Exception as e:
        return f"ERROR: {e}"


@mcp.tool()
def similar_challenges(technique: str | None = None, challenge_id: str | None = None) -> str:
    """Find previously solved challenges using a similar technique or similar
    to a given challenge_id — use this BEFORE cold-solving a new challenge."""
    try:
        params = {}
        if technique:
            params["technique"] = technique
        if challenge_id:
            params["challenge_id"] = challenge_id
        return json.dumps(_get("/api/v2/learning/similar-challenges", params), indent=2)
    except Exception as e:
        return f"ERROR: {e}"


@mcp.tool()
def technique_recommendations(challenge_id: str) -> str:
    """Get graph-derived technique/tool recommendations for a challenge id,
    based on what worked on similar past challenges."""
    try:
        return json.dumps(_get(f"/api/v2/learning/strategy/{challenge_id}"), indent=2)
    except Exception as e:
        return f"ERROR: {e}"


@mcp.tool()
def graph_health() -> str:
    """Check whether the ctf-platform API and its Neo4j backend are reachable."""
    try:
        return json.dumps(_get("/api/health"), indent=2)
    except Exception as e:
        return f"ERROR: {e} (platform down? try: docker restart ctf-platform-fastapi-1)"


if __name__ == "__main__":
    mcp.run(transport="stdio")
