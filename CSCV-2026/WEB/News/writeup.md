# Inoffice

## Category
Web

## Points
496

## Summary
HAProxy gates the `/office` path and multipart file uploads to internal
networks only (`192.168.17.0/24`, `10.0.17.0/24`), checked via source IP.
Behind it, a Flask backend exposes:
- `GET /healthcheck?method=X&url=Y&headers=Z` — an SSRF primitive (blocklists
  only exact-string `127.0.0.1`/`localhost`, trivially bypassable).
- `POST /office-process` — accepts a file upload and deserializes it via a
  `RestrictedUnpickler` (blocks only `builtins.exec/eval/__import__`).

The intended chain uses the SSRF to reach the internally-gated
`/office-process` endpoint and a pickle-deserialization bypass in
`RestrictedUnpickler.find_class()` to achieve RCE and read the flag.

## Flag
`CSCV{l33t-me+1Nnnn-!!!!!!!!;}`

## Source files
`CSCV-2026/WEB/News/src/public/`:
- `haproxy/haproxy.conf`
- `backserver/src/app.py`
- `backserver/src/utils.py`
- `backserver/src/templates/office.html`, `index.html`
- `docker-compose.yaml`

See `AGENT_HANDOFF.md` in the same directory for the vulnerability analysis
notes gathered while solving.
