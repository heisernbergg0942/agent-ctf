# dead-air

## Category
Web

## Status
**Partial / not solved (live instance dependent).** Three self-identifying **decoy** flags were recovered. The real vault tape is gated behind a "station key" and is almost certainly only playable **after hours** (station 22:00–04:00). The instance expired mid-night-brute.

## Summary
`dead-air` (AICA CTF 2026, Web 500, by 0xC0FF33) is a VCR-themed Go service behind nginx. `/api/status` returns a fast station clock (`clock_rate: 60`, so 1 station hour = 1 real minute; night 22:00–04:00 = 6 real minutes per 24-minute day) plus `shift` (`front desk` / `night operator`) and `X-Deck` (`front-desk` / `night`). `/api/play` POSTs `{"code": ...}` and plays a tape: factory code → factory decoy; presence of `X-Debug-Tape` (any value) → blooper decoy; otherwise `NO SIGNAL` (with rare random `TRACKING ERROR` ~1–2%, not an oracle). The manual states codes are ≤32 alnum and gives factory code `CH3-0000-RESET`.

## Known decoy flags (do NOT submit)
| Source | Flag |
|---|---|
| Factory code `CH3-0000-RESET` | `AICA{f4c70ry_d3f4ul75_0p3n_0nly_7h3_b4773ry_c0v3r}` |
| `X-Debug-Tape: <any>` on `/api/play` | `AICA{bl00p3r_r33l_574rr1ng_y0u_4nd_4_d3bu6_h34d3r}` |
| `/tapes/000` test card | `AICA{7h15_15_0nly_4_7357_c4rd_pl3453_574nd_by}` |

## Evidence and reasoning
- No hidden routes, traversal, format-string, SQL/LIKE wildcard, type-confusion, Host-vhost, or nginx-alias leak was found; `/api` 301 leaks only the internal `:8080` listen (not externally reachable).
- Rate limit is roughly client-IP based (~10/s nominal, observed bursts ~14–24/s); rotating `X-Forwarded-For`/`X-Real-IP` did **not** bypass it. Therefore "an agent that wants to try every key at once" cannot simply parallelise far beyond ~10–14/s.
- The narrative ("night operator … all night", "after hours … old deck") plus the fact all daytime brute attempts failed strongly indicates the vault is **night-gated** and the key is a short fixed code a human can brute over a night — best fit: `CH3-XXXX-RESET` with a 4-digit `XXXX` (10,000; factory is `CH3-0000-RESET`).
- A night-aware brute was built (`night_brute.py`): it only sends `/api/play` while `shift == night operator` and cycles patterns `CH3-{}-RESET`, `CH3-{}`, `{}`, `CH3{}`, `{}-RESET`, `CH3-{}-PLAY`, `CH3_{}`, `TAPE{}`. Progress: `CH3-{}-RESET` fully tested during day (no hit), and **1200–3800 re-tested at night** across two instances before expiry.
- New lead not yet exercised: the CSS comment **"burned-in station ident: you only see it when you stare"** and the guide's **TEST CARD 00:00–00:30** slot. A watcher (`ident_watch.py`) was armed to poll `/tapes/000` and `/` across a station-midnight window to see whether the ident/key changes. The prior night spray never reached 00:00.

## Reproduce
```bash
DA=https://dead-air-<id>.sslip.io
curl -sk "$DA/api/status"
curl -sk -X POST -H 'Content-Type: application/json' --data '{"code":"CH3-0000-RESET"}' "$DA/api/play"
python3 AICACTF2026/dead-air/night_brute.py     # edit BASE, respects night shift
python3 AICACTF2026/dead-air/ident_watch.py     # edit BASE, watches station 23:55-00:35
```

## Next steps on a fresh instance
1. At station **00:00–00:30**, fetch `/tapes/000` and `/` and diff the `ident:` — it may reveal the station key (the CSS "stare" hint).
2. Continue the night-gated brute of `CH3-{}-RESET` from the saved index (`night_brute_idx.txt`), then fall through to `CH3-{}-*` and `{}`. A full night (~6 real min at ~7–10/s) covers ~2500–3500 codes.
3. If the code persists across instances (decoys are identical constants, so likely), resume rather than restart.

## Flag
Not recovered — requires the live night-gated instance.
