---
name: ctf-web-reference-library
description: >
  Uses the locally mirrored HackTricks and PayloadsAllTheThings references to
  find evidence-matched web CTF payloads and bypasses. Use only after the web
  surface and relevant vulnerability class have been established.
metadata:
  user-invocable: "true"
  argument-hint: "<vulnerability-class-or-target-path>"
---

# Web CTF Reference Library

Use this as a **retrieval layer**, not a payload cannon. First load `ctf-web`
and prove the target's route, parser, framework, authentication state, and
injection context. Then search the local references for payload families that
match the demonstrated condition.

## Local Sources

```text
.opencode/ctf-sources/payloads-all-the-things/
.opencode/ctf-sources/hacktricks/src/pentesting-web/
.opencode/ctf-sources/hacktricks/src/network-services-pentesting/
.opencode/ctf-sources/dsh-ctf-mode/skills/ctf-web/
```

## Retrieval Procedure

1. State the sink and evidence: e.g. “a JSON field reaches a Mongo query”,
   “a filename reaches GNU tar”, or “a template expression is evaluated by
   Jinja2.” Do not search merely from a challenge title.
2. Locate the smallest matching reference section:

```bash
rg -n -i 'jinja|ssti|mongoose|\$ne|graphql|jwt|tar|upload|ssrf' \
  .opencode/ctf-sources/payloads-all-the-things \
  .opencode/ctf-sources/hacktricks/src/pentesting-web
```

3. Adapt one candidate for the exact request grammar, encoding layer, and
   expected response. Test a harmless signal first: a reflected calculation,
   controlled delay, benign file read, or an authorization boundary check.
4. Capture the full request and response. Escalate only after the signal is
   reproduced.
5. Preserve the source path and payload rationale in `notes.md`; a copied
   payload that fails is evidence, not a reason to spray variants.

## High-Value Routes

| Proven observation | Search terms |
|---|---|
| Object ID accepted without ownership check | `IDOR`, `BOLA`, `Mass Assignment` |
| JSON operator reaches database query | `NoSQL Injection`, `$ne`, `$regex` |
| Signed token verifier accepts attacker-controlled algorithm/key path | `JSON Web Token`, `algorithm confusion` |
| XML/template/parser processing | `XXE`, `SSTI`, engine name |
| Server fetches URL, archive, or filename | `SSRF`, `Zip Slip`, `Directory Traversal`, `File Inclusion` |
| Admin/report browser interaction | `XSS Injection`, `Headless Browser`, `CSRF` |
| Proxy/cache semantic mismatch | `Request Smuggling`, `Web Cache Deception`, `HTTP Parameter Pollution` |

## Guardrails

- Target only supplied CTF URLs and infrastructure.
- Never run every payload from a reference file. Use one hypothesis at a time.
- Confirm framework/version-specific syntax before using a bypass.
- Do not equate a WAF response with vulnerability proof; compare behavior using
  controlled paired requests.
- Finish with a scripted, reproducible request and an independently verified flag.
