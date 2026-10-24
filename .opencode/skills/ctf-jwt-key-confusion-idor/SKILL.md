---
name: ctf-jwt-key-confusion-idor
description: Use when JWT accepts HS256 with a public-key HMAC secret.
---
# JWT RS256->HS256 Key Confusion (+ IDOR key leak)

Proven on: cinekh-tickets (KTORM), Overclock/YamalBio (CNCC).

## Attack
A verifier may accept BOTH RS256 and HS256, and the HS256 branch uses the
**public key PEM string** as the HMAC secret. The public key is public by
design, so anyone can forge an `alg:HS256` token.

```python
import hmac, hashlib, base64
sig = base64.urlsafe_b64encode(hmac.new(public_pem_bytes,
      f'{hdr}.{pay}'.encode(), hashlib.sha256).digest()).rstrip(b'=')
# token = f'{hdr}.{pay}.{sig.decode()}'
```
Modern PyJWT refuses PEM-shaped HMAC keys (to block exactly this), so sign the
HS256 branch manually as above.

## Getting secrets via IDOR
A privileged endpoint often leaks the real signing key through an **IDOR** on
`/api/users/{id}` that reads any user with any authenticated token; users with
`can_edit_yaml_bio` / privileged roles expose their `sign_key`.
- Port-scan for the real backend (FastAPI on 8000) when a PHP proxy is a red
  herring; `/openapi.json` reveals every REST+GraphQL endpoint.

## When to suspect
- JWKS endpoint exposing the realm public key + verifier accepts two algs.
- A numeric user endpoint returns other users' secret fields with no authz.
