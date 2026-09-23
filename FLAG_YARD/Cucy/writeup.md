# Cucy

## Category
Web (FlagYard, easy, 110 pts) — Flask/Python

## Summary
The login page advertises demo accounts. After login the server sets a **`session_token` cookie
that is `base64(pickle.dumps(dict))` with no signature**:

```python
{'username': 'user', 'role': 'user',
 'created_at': datetime.datetime(2026, 9, 16, 9, 33, 58, 225771),
 'expires_at': datetime.datetime(2026, 9, 16, 11, 33, 58, 225774),
 'is_authenticated': True}
```

`/admin` authorises from `role` inside that client-controlled blob, so flipping `role` to `admin`
and re-sending the cookie returns the flag. The same primitive is the classic **insecure
deserialization** sink (unpickling attacker bytes is code execution in CPython); only the data
field was flipped here, no code was executed.

**Flag (this instance): `FlagY{2571d393fffb989f6d08d9066d538056}`** — the public writeups carry
other instances' values (`55562d0d…`, `f67f38ea…`).

## Steps
1. **Login** `POST /login` with `username=user&password=user123` (advertised on the page; `demo/demo123`
   also exists). Response sets `session_token`.
2. **Decode** — base64 → pickle, using a **restricted unpickler** (only builtins + `datetime.datetime`,
   so a hostile `__reduce__` cannot run while *I* am the one analysing). The value is the dict above.
3. **Control** — the authentic cookie on `/admin` → `403 {"error":"Admin access required"}`.
4. **Forge** — set `role='admin'` and re-dump: `base64.b64encode(pickle.dumps(sess))`; send it as
   the `session_token` cookie.
5. **Read** — `GET /admin` → `200 {"active_users":2,"flag":"FlagY{2571d393fffb989f6d08d9066d538056}",
   "server_info":"Cucy Server v1.3","system_status":"operational"}`.

## Verification
Three reads of the flag, the last two from **fresh logins**, the third using a **different forge
mechanism** (no re-pickling at all — the byte stream is patched in place):

| read | mechanism | result |
|---|---|---|
| 1 | decode → flip `role` → re-pickle (default protocol) | `FlagY{2571d393fffb989f6d08d9066d538056}` |
| 2 | same, brand-new login (proves stability, not a cached response) | same |
| 3 | **wire patch**: swap `\x8c\x04user\x94` → `\x8c\x05admin\x94` for the `role` value and recompute the protocol-5 `FRAME` length | same |

Negative controls / oracles observed:

| request | response | meaning |
|---|---|---|
| authentic cookie on `/admin` | `403 {"error":"Admin access required"}` | cookie valid, role insufficient → a later 200 is a real forge |
| garbage cookie (`not-base64-at-all`) | `401 {"error":"Invalid session"}` | unparseable |
| flipped role but with `created_at`/`expires_at` as floats | `401 {"error":"Invalid session"}` | the server **requires the original datetime types** — change only what you must |
| re-dump with `pickle` protocol 2 | `401 {"error":"Invalid session"}` | this app rejected the alternative protocol; default protocol worked |

So the 401-vs-403 split is the oracle: 403 = your serialization was accepted, 401 = it was not.

## Reproduce
```bash
cd FLAG_YARD/Cucy
python3 solve_cucy_local.py http://k9604aecf05c10236c77fa7a2ed5271ec.playat.flagyard.com  # chain + controls
python3 verify_cucy.py     http://<host>   # re-reads, controls, protocol/type probes
python3 wire_patch_forge.py http://<host>  # wire-level forge (no re-pickle; MEMOIZE + FRAME pitfalls)
```
Public references kept in `extracted/`: `fares_solve_cucy.py`, `fares_Cucy_Writeup.md`, and the
mirror's `solution.md` (all other instances).

## Techniques
`UnsignedSerializedSessionCookie` (base64 pickle) · `PickleFieldFlip` (role escalation) ·
`WireLevelPicklePatching` (MEMOIZE + FRAME length) · `SessionErrorCodeOracle` (401 vs 403).

## Flag
FlagY{2571d393fffb989f6d08d9066d538056}
