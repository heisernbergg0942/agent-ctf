#!/usr/bin/env python3
"""Seed the local Neo4j graph with safe bug-hunting research knowledge.

This knowledge base models authorized research methodology and reporting
discipline.  It deliberately excludes targets, credentials, exploit payloads,
and live-environment procedures.
"""

from __future__ import annotations

import json
import subprocess
import sys

from neo4j import GraphDatabase


SOURCE = "CTF-SanBox/scripts/seed_bug_hunting_knowledge.py"

DOMAINS = [
    ("governance", "Program governance and scope", "Authorization, rules of engagement, and safe testing boundaries."),
    ("mapping", "Attack-surface mapping", "Inventory and model approved systems before testing."),
    ("application", "Application security", "Trust boundaries, identity, input handling, and feature interactions."),
    ("api", "API and data access", "Object authorization, tenancy, schemas, and data-flow review."),
    ("workflow", "Business workflows", "State changes, financial integrity, concurrency, and abuse cases."),
    ("platform", "Platform and integrations", "Cloud, SaaS, mobile, AI, and third-party trust boundaries."),
    ("validation", "Validation and disclosure", "Reproducibility, impact evidence, remediation, and coordinated disclosure."),
    ("research", "Zero-day research lifecycle", "Authorized novelty research, root-cause analysis, variant review, and learning."),
]

TOPICS = [
    ("scope-authorization", "Scope and authorization", "governance", "Confirm written scope, permitted methods, rate limits, and stop conditions before testing."),
    ("asset-inventory", "Asset inventory", "mapping", "Maintain an approved inventory of applications, APIs, integrations, and ownership."),
    ("threat-model", "Threat modeling", "mapping", "Map assets, actors, data, trust boundaries, and high-value abuse paths."),
    ("identity-session", "Identity and session boundaries", "application", "Review authentication transitions, session lifecycle, recovery, and privilege changes."),
    ("authorization-consistency", "Authorization consistency", "application", "Compare authorization decisions across equivalent routes, roles, and clients."),
    ("input-data-flow", "Input and data-flow review", "application", "Trace untrusted input through parsing, storage, rendering, and downstream services."),
    ("api-object-authorization", "API object authorization", "api", "Validate ownership and tenant isolation at every object-level operation."),
    ("api-schema-contract", "API schema and contract review", "api", "Compare documented and observed fields, versions, and server-side enforcement."),
    ("sensitive-data", "Sensitive-data handling", "api", "Identify collection, exposure, retention, and access controls for sensitive data."),
    ("workflow-integrity", "Workflow integrity", "workflow", "Model valid state transitions and test whether controls hold across alternate paths."),
    ("concurrency-state", "Concurrency and state", "workflow", "Assess race-prone state changes with safe, authorized test data and bounded rates."),
    ("financial-integrity", "Financial and entitlement integrity", "workflow", "Review balances, refunds, quotas, billing, and authorization of value-changing operations."),
    ("cloud-boundaries", "Cloud and SaaS boundaries", "platform", "Review least privilege, data isolation, service identities, and configuration ownership."),
    ("client-mobile", "Client and mobile boundaries", "platform", "Compare client behavior with server enforcement and protect local sensitive material."),
    ("ai-system-boundaries", "AI system boundaries", "platform", "Assess model, tool, retrieval, and human-approval boundaries for unauthorized actions or data exposure."),
    ("third-party-trust", "Third-party trust boundaries", "platform", "Map callbacks, webhooks, OAuth/OIDC, SDKs, and vendor data flows."),
    ("minimal-reproducer", "Minimal safe reproducer", "validation", "Document the smallest authorized demonstration that proves impact without unnecessary exposure."),
    ("impact-evidence", "Impact evidence", "validation", "Quantify realistic impact using synthetic or minimally exposed data."),
    ("responsible-disclosure", "Responsible disclosure", "validation", "Report clear evidence, remediation guidance, and coordination timelines through approved channels."),
    ("fix-verification", "Fix verification", "validation", "Retest remediations and nearby variants within the agreed scope."),
    ("root-cause", "Root-cause analysis", "research", "Identify the flawed assumption or control boundary that produced a finding."),
    ("variant-analysis", "Variant analysis", "research", "Search the same codebase or design family for equivalent authorized weaknesses after confirmation."),
    ("patch-diff-review", "Patch and change review", "research", "Review approved changes for security regressions, incomplete fixes, and boundary shifts."),
    ("safe-fuzzing", "Safe fuzzing discipline", "research", "Use bounded inputs, non-production environments where possible, and defined crash/report handling."),
]

GUIDELINES = [
    ("written-scope", "Use only explicitly authorized assets and methods."),
    ("minimize-impact", "Prefer synthetic data, low request rates, and the least invasive validation that proves impact."),
    ("protect-data", "Do not retain or disclose unnecessary sensitive data discovered during research."),
    ("no-unapproved-exploitation", "Do not escalate beyond what the program explicitly authorizes."),
    ("responsible-coordination", "Use the program's disclosure channel and allow remediation before public discussion."),
]


def connect():
    """Use the local container's existing Neo4j credential without printing it."""
    auth = subprocess.run(
        ["docker", "exec", "ctf-platform-neo4j-1", "printenv", "NEO4J_AUTH"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    user, password = auth.split("/", 1)
    return GraphDatabase.driver("bolt://localhost:7687", auth=(user, password))


def run(session, query: str, params: dict) -> dict:
    return {"rows": [dict(record) for record in session.run(query, **params)]}


def main() -> int:
    driver = connect()
    with driver.session() as session:
        run(session, """
            MERGE (kb:KnowledgeBase {id: 'authorized-bug-hunting-zero-day-research'})
            SET kb.name = 'Authorized Bug Hunting and Zero-Day Research',
                kb.description = 'Methodology and safety knowledge for authorized vulnerability research.',
                kb.scope = 'No target data, credentials, payloads, or live exploit procedures.',
                kb.source = $source, kb.version = 1
        """, {"source": SOURCE})
        run(session, """
            UNWIND $domains AS item
            MERGE (d:KnowledgeDomain {id: 'bhzd:' + item[0]})
            SET d.name = item[1], d.description = item[2], d.source = $source
            WITH d
            MATCH (kb:KnowledgeBase {id: 'authorized-bug-hunting-zero-day-research'})
            MERGE (kb)-[:HAS_DOMAIN]->(d)
        """, {"domains": [list(item) for item in DOMAINS], "source": SOURCE})
        run(session, """
            UNWIND $topics AS item
            MERGE (t:ResearchTopic {id: 'bhzd:' + item[0]})
            SET t.name = item[1], t.domain = item[2], t.summary = item[3],
                t.research_mode = 'authorized', t.source = $source
            WITH t, item
            MATCH (d:KnowledgeDomain {id: 'bhzd:' + item[2]})
            MERGE (d)-[:COVERS]->(t)
        """, {"topics": [list(item) for item in TOPICS], "source": SOURCE})
        run(session, """
            UNWIND $guidelines AS item
            MERGE (g:ResearchGuideline {id: 'bhzd:' + item[0]})
            SET g.name = item[0], g.summary = item[1], g.source = $source
            WITH g
            MATCH (kb:KnowledgeBase {id: 'authorized-bug-hunting-zero-day-research'})
            MERGE (kb)-[:REQUIRES]->(g)
        """, {"guidelines": [list(item) for item in GUIDELINES], "source": SOURCE})
        summary = run(session, """
            MATCH (kb:KnowledgeBase {id: 'authorized-bug-hunting-zero-day-research'})
            OPTIONAL MATCH (kb)-[:HAS_DOMAIN]->(d:KnowledgeDomain)
            OPTIONAL MATCH (d)-[:COVERS]->(t:ResearchTopic)
            OPTIONAL MATCH (kb)-[:REQUIRES]->(g:ResearchGuideline)
            RETURN count(DISTINCT d) AS domains, count(DISTINCT t) AS topics,
                   count(DISTINCT g) AS guidelines
        """, {})
    driver.close()
    print("[+] Neo4j bug-hunting knowledge base seeded:", summary["rows"][0])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (subprocess.CalledProcessError, RuntimeError, ValueError) as exc:
        print(f"[-] Seed failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
