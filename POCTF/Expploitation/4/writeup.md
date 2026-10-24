# A Few Seconds Either Way

## Category

Exploitation (web race condition)

## Summary

The read route checks that a user-selected key is allowlisted, pauses for 150
ms, and only then resolves the key's storage link. During that pause, the
unrestricted update route can retarget the already-checked `public` key to the
`secret` storage slot. The pending read then returns the secret value.

## Steps

1. Start `POST /vault/read` with `{"key":"public"}`.
2. Roughly 30 ms later, send `POST /vault/update` with
   `{"key":"public","link_to":"secret"}` over a separate connection.
3. Collect the first response. It should have passed its allowlist decision
   before resolving `public` as the secret storage slot.

## Reproduce

```bash
python3 solve.py --base-url 'https://<challenge-host>' --cookie '<session-cookie>'
```

## Flag

POCTF{130.1486.15f6785ebb5f7e93.OWUNJ3W6H6OWNFD7YUBNFVX3ON}
