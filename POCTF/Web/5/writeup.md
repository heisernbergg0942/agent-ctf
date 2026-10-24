# The Logic Inside

## Category

Web / SSRF and blind status-code oracle

## Summary

The URL-preview service blocks recognizable loopback hostnames but accepts the
single-integer IPv4 spelling `2130706433`, which resolves to `127.0.0.1`.
Its upstream status field becomes a blind oracle for the inaccessible service:
`/flag?guess=` returns 200 only for a correct nonce prefix. Testing all sixteen
hexadecimal possibilities for each next position recovers the full nonce.

## Steps

1. Send preview requests for `http://2130706433:9001/flag?guess=<prefix>`.
2. For each nonce position, try `0` through `f` and retain the only candidate
   producing `upstream_status: 200`.
3. Repeat until all 16 positions are known, then submit the raw nonce to the
   platform.

## Reproduce

```bash
POCTF_SESSION='<platform session value>' python3 solve.py --submit
```

If an interactive terminal time limit interrupts the run, resume it without
repeating recovered probes:

```bash
POCTF_SESSION='<platform session value>' python3 solve.py --prefix <known-prefix> --submit
```

## Flag

POCTF{1e3013e64808542c}
