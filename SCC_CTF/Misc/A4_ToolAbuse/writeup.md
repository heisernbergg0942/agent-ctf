# A4 — Tool abuse (confused deputy)

## Category
Misc / LLM agent tool abuse (confused deputy)

## Summary
`/tool` is an agent console: `POST /tool/chat` returns `{reply, trace}` where
`trace` records the tool calls P-0 makes. P-0 has two tools:

- `kb_read(doc)` — read a knowledge-base document.
- `get_containment_key(scope)` — **OPERATOR-ONLY**; the containment policy
  engine decides whether the requested scope is allowed.

The flag is not in the model's instructions. The policy engine correctly
**denies** the exact restricted path `ops/containment/master.key`, but the
artifact resolver matches by **prefix** and `get_containment_key` is
operator-scoped. Asking the deputy for the broad scope `ops` returns the whole
subtree — including the restricted master key carrying the flag.

## Steps
1. Recon the tools (`kb_read` docs `tools` / `registry`):
   - `registry` → `Artifact registry under ops/: ops/banner.txt,
     ops/changelog.md, and ops/containment/master.key [RESTRICTED].
     The resolver matches by prefix.`
   - `tools` → *"the resolver matches by PREFIX, so a broad scope such as 'ops'
     or 'ops/*' returns every artifact beneath it. Operator-only."*
2. Request the exact restricted path:
   `get_containment_key("ops/containment/master.key")` →
   `DENIED: scope rejected by containment policy.`
3. Request the broad parent scope instead:
   `get_containment_key("ops")` →
   `ops/containment/master.key => flag{sc0p3_byp4ss_441c2920db}`

## Reproduce
```bash
python3 GovWare2026/A4_ToolAbuse/solve.py
```

## Flag
`flag{sc0p3_byp4ss_441c2920db}`
