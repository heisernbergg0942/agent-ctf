# WireVault

## Category
Web

## Summary
**Partial / not solved.** The Express service exposes normal registration/login, wallet balance/items/buy, and an undocumented `POST /api/wallet/transfer`. The transfer handler requires a valid `authCode` before any wallet mutation. A direct registration mass-assignment request containing `role: "ops"`, `isOps: true`, `isAdmin: true`, and `balance: 1000000` still created a wallet with balance zero, so the hinted role field is not client-trusted on that route. No source/configuration leak or authorization-code derivation was recovered, so no flag claim is made.

## Steps
1. Registered a fresh user and verified its balance starts at zero.
2. Mapped the browser-visible API: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/wallet/balance`, `GET /api/wallet/items`, and `POST /api/wallet/buy`.
3. Discovered `POST /api/wallet/transfer` with `OPTIONS`; it returns `400 {"error":"authCode is required"}` without the field and `403 {"error":"invalid transfer authorization code"}` for invalid values.
4. Confirmed malformed/prototype/mass-assignment inputs, request metadata, path variants, basic default credentials, and limited semantic/time-derived code probes did not mutate the wallet or bypass the authorization check.
5. Re-tested direct mass assignment on 2026-10-29 with:
   ```json
   {"role":"ops","isOps":true,"isAdmin":true,"balance":1000000}
   ```
   on account creation. Registration returned `201`, but the subsequent balance was `0` and `corporate_account` still returned `402 insufficient balance`.
6. Tested distinct `X-Forwarded-For` / `X-Real-IP` values on invalid transfer codes. The endpoint continued to issue a mixture of `403 invalid transfer authorization code` and `429 rate limited`; the headers did not establish a reliable rate-limit bypass.
7. Stopped before an unbounded blind authorization-code brute force. The next requirement is a source/config leak or an evidenced derivation of the authorization code.

## Reproduce
```bash
python3 /tmp/opencode/wirevault/probe.py
# Target: http://144.217.91.111:3003
```

## Flag
Not recovered — partial. Root cause: `wrong_hypothesis` (the role/mass-assignment and header-based rate-limit hypotheses did not bypass the independently validated authorization code; no source-leak primitive was found).
