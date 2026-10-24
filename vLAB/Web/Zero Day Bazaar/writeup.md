# Zero Day Bazaar

## Category
Web

## Summary
Multi-service marketplace on host `.9`. The chain runs unauthenticated Redis → prototype pollution for
privilege escalation → a negative-amount transfer to mint funds → SSTI in the support form for RCE →
cloud IMDS, where the provisioning user-data defines the flag (the on-disk copy is root-only `0400`).

## Steps
1. **Unauthenticated Redis** — connect directly and read `bazaar:secret`, then log in.
2. **Prototype pollution** — `POST /api/settings` with `{"__proto__": {"isAdmin": true}}` pollutes the
   shared prototype so the session is treated as admin, unlocking `/api/balances`.
3. **Negative-amount transfer** — the transfer endpoint never validates sign, so a negative amount
   reverses the direction and mints funds.
4. **SSTI in `/support`** — the support message is rendered as a template, giving RCE.
5. **IMDS pivot** — from RCE, query the instance metadata service; the provisioning user-data contains
   the flag (verified via the portal, since the on-disk file is root-owned `0400`).

## Reproduce
```bash
python3 vLAB/Web/Zero Day Bazaar/solve.py
```

## Flag
vLAB{z3r0_d4y_m4rk3t_f3ll}
