# Mukbang Shop: Cloud Keys in Bloom

## Category
Web (OAuth / OpenID Connect, SSRF)

## Summary
Local replica of PortSwigger's "SSRF via OpenID dynamic client registration",
dressed as a flower-delivery shop (Mukbang Shop) with its own OpenID provider
(Mukbang ID). The provider exposes an unauthenticated dynamic client
registration endpoint (`POST /reg`) and stores the client's `logo_uri` without
validation. The consent page's logo route (`GET /client/<id>/logo`) fetches that
URL server-side and returns the body, so pointing `logo_uri` at the cloud
metadata service leaks the `admin` role's `SecretAccessKey`.

Solved 2026-10-07 with Burp Suite Community Edition (Repeater only, no
Collaborator).

## Steps
1. Sign in as `wiener:peter` with Burp Proxy on and review the HTTP history on
   both hosts (shop and identity provider).
2. Read `/.well-known/openid-configuration` on the identity provider and find
   `registration_endpoint` (`/reg`), which never appears in a normal login.
3. Register a client with JSON (`Content-Type: application/json`) whose
   `logo_uri` points at the metadata service's
   `/latest/meta-data/iam/security-credentials/admin/` path. The response is
   `201 Created` with a `client_id`.
4. Request `/client/<client_id>/logo`. The "logo" is the metadata JSON
   containing `SecretAccessKey`.
5. Submit the key on the shop's Security page.

Pitfalls hit along the way:
- Browsers skip the proxy for `127.0.0.1`, so Burp saw nothing. Fixed by
  running with `MUKBANG_HOSTS=1`, which serves the lab on
  `shop.127.0.0.1.nip.io:5000` and `id.127.0.0.1.nip.io:5001`.
- Typo `/.well-know/` returned 404.
- First `/reg` attempt was form-encoded with an empty body; the endpoint only
  accepts JSON.

## Reproduce
```bash
MUKBANG_HOSTS=1 python3 CTF_Challenges_Builder/oast-practice-lab/app.py
```
Then repeat the steps above in Burp Repeater against
`http://id.127.0.0.1.nip.io:5001`, and submit at
`http://shop.127.0.0.1.nip.io:5000/security`.

Real PortSwigger lab: same steps, with
`http://169.254.169.254/latest/meta-data/iam/security-credentials/admin/` as the
`logo_uri`.

## Flag
No static flag. The `SecretAccessKey` is random per lab start; solved when the
Security page accepts it ("Congratulations, you solved the lab!").
