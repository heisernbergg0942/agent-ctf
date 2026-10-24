# Poisoned Well

## Category

Web / web cache poisoning

## Summary

The response cache uses only the request path and reader session cookie as its
key. The application nevertheless uses `X-Forwarded-Host` to build its
canonical URL and footer. Since that header is absent from the cache key, a
response generated with an attacker-controlled forwarded host is returned to a
subsequent ordinary request using the same reader session.

## Steps

1. Log in with a fresh `POISON1` challenge token to receive the reader cookie.
2. Clear the team cache through `/reset`.
3. Request `/` with `X-Forwarded-Host: cache-poisoned.example`; it is a cache
   miss and stores the reflected hostname.
4. Request `/` normally. It is a cache hit and still contains
   `cache-poisoned.example` in the canonical link.
5. Call `/verify` to receive the flag.

## Reproduce

```bash
python3 solve.py '<fresh POISON1 token>'
```

## Flag

POCTF{82.1486.NU4NFGHPNB6DCUM2.2XAYXQ7SLR6T6CA7NDB22257I5}
