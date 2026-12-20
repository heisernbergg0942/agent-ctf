# EchoGate

## Category
Web (reverse-proxy path-filter bypass → request smuggling/pipelining + trusted-header spoofing)

## Summary
`EchoGate` is a two-tier service: a public gateway on `:3005` that only lets
paths under `/api/` through (`403 path not allowed` otherwise) and proxies
allowed requests to an internal backend (`/api/echo` echoes the request body).
Two flaws chain together:

1. **The gateway only validates the first request on a connection.** Once a
   keep-alive connection has been opened with an allowed request
   (`GET /api/echo`), any further HTTP/1.1 requests pipelined on that same
   socket are passed to the backend **without** the path allowlist check.
2. **The backend trusts a spoofable header for "internal origin".** Its
   internal-only route `/admin/flag` returns
   `403 admin access requires internal origin` unless the request carries
   exactly `X-Forwarded-For: 127.0.0.1`. Because the smuggled request bypasses
   the gateway, the client sets that header itself.

Combining them yields the flag from `/admin/flag`.

## Steps
1. **Recon** — `GET /` → `403 path not allowed`. Enumerating prefixes shows the
   allowlist is `path.startswith("/api/")`: `/api` → 403, `/api/` and unknown
   `/api/*` → `404 not found` (keep-alive, from the backend), while `/api/echo`
   returns `200 echo: <body>` (body is echoed for POST).
2. **Spot the layering** — gateway rejections (`403`/`429`) close the
   connection (`Connection: close`); forwarded responses keep it alive. The
   gateway is a reverse proxy in front of a separate backend.
3. **Find the internal route** — the gateway blocks non-`/api/` paths, but a
   second request sent on an already-open connection is forwarded verbatim.
   Enumerating on that pipe reveals `/admin/flag`:
   `403 admin access requires internal origin`.
4. **Spoof the origin** — send the smuggled request with
   `X-Forwarded-For: 127.0.0.1`; the backend accepts it and returns the flag.
   (`X-Real-IP`, `Client-IP`, `Forwarded: for=...`, or a list-valued
   `X-Forwarded-For` all still 403 — the check is an exact match.)
5. **Reproduce** — `solve.py` opens one socket, sends the allowed
   `GET /api/echo` first, then pipelines
   `GET /admin/flag` with `X-Forwarded-For: 127.0.0.1` and parses the flag.

## Reproduce
```bash
python3 CTF-african/web-echogate/solve.py
# or
python3 CTF-african/web-echogate/solve.py --host 169.58.126.107 --port 3005
```

Raw equivalent:
```bash
printf 'GET /api/echo HTTP/1.1\r\nHost: 169.58.126.107:3005\r\n\r\nGET /admin/flag HTTP/1.1\r\nHost: 169.58.126.107:3005\r\nX-Forwarded-For: 127.0.0.1\r\nConnection: close\r\n\r\n' \
  | nc 169.58.126.107 3005
```

## Flag
CTF{12de61a5e5def6eb9d565836bd461566}
