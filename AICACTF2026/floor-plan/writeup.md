# floor-plan

## Category
Web

## Status
**Partial / not solved.** Live instance expired mid-exploration. A **decoy** flag was recovered from the platform tenant's lookup table; the real "vault" (room 0's API secret / master credential) was not recovered.

## Summary
`floor-plan` (AICA CTF 2026, Web 500, by 0xC0FF33) is a FastAPI + `lupa` (Lua 5.4) "Tariff edge node". Tenants claim rooms in a shared 1 MiB arena (128 rooms). Each room stores a name, settings (≤32 bytes compact JSON), an API secret, and a 128-byte lookup table. Tenants deploy a small expression language ("Tariff rules") that is interval-verified for memory safety and compiled to Lua. `GET /quote/<tenant>` runs the tenant's rule against its own room.

Room 0 is the `platform` tenant; its API secret is the node master credential. The task is to break the verifier/arena to read it.

## Key findings
1. **`/quote/platform?zone=0..127` dumps the platform tenant's 128-byte table as ASCII**:
   `AICA{7h47_w45_7h3_r473_c4rd_n07_7h3_v4ul7}` — a **decoy** ("that was the rate card, not the vault"). The rest of the table is zero.
2. Only `platform` and `platform-staging` are reserved tenants; no hidden tenant names found.
3. Input clamping is host-side and consistently enforced (per-rule, multi-input, duplicates, out-of-range, i32 boundaries, and even on the express lane).
4. The interval verifier + Lua codegen were fuzzed extensively and behaved **soundly/faithfully**: arithmetic boundaries, C-trunc `/` and signed `%`, `min/max/abs`, `if`, i32 overflow rejection, `tbl[...]` index ∈[0,127] checks (including nested `tbl` as an index), many-`let`/deep-nesting limits, large-constant folding, canonical proof/pretty-printer (no parenthesis collisions), and the 30s "express" JIT specialization (min/`%`/variable-divisor division all preserved C semantics after warm-up).
5. `settings` are length-checked on the escaped JSON form; no >32-byte overflow. Names are locked to `[a-z0-9-]`, 3–24 chars, reserved `platform*` names blocked.
6. Deploy is atomic (concurrent-deploy race did not desync stored source/inputs/compiled rule); per-tenant rule execution is not cross-contaminated.
7. Settlement/compaction did not change table reads (no stale-pointer/torn-read observed), even with the arena filled to capacity ("this edge node is full").

## Decoy flag (do NOT submit)
`AICA{7h47_w45_7h3_r473_c4rd_n07_7h3_v4ul7}`

## Reproduce (needs live instance)
```bash
FP=https://floor-plan-<id>.sslip.io
curl -sk "$FP/quote/platform?zone=0"          # 65 = 'A'
# dump zone 0..127 -> ASCII decoy "AICA{...rate card...}"
python3 AICACTF2026/floor-plan/dump_tenants.py   # (BASE edit needed)
```

## Next steps on a fresh instance
- The intended primitive is almost certainly a verifier/host mismatch yielding `tbl[i]` with `i > 127` on the **standard** lane (arena-wide bounds). Remaining untested ideas: arena/allocator slot→room confusion, a `let`/register-allocation edge at the exact 24/400 limits, or an express-view base-offset bug during settlement.
- Room size ≈ 1 MiB / 112 ≈ 9 KiB, so small (±254) OOB cannot reach room 0; a true large-index bypass is required.

## Flag
Not recovered — live instance required.
