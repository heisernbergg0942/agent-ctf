# No Structure Required

## Category

Web / NoSQL injection and broken access control

## Summary

SecureNotes passes JSON `username` and `password` values directly into its
document-store authentication query. Supplying `$ne` operators instead of
strings authenticates as the first user. The post-login browse route then
accepts any collection name without role validation, so `col=secrets` exposes
the supposedly unavailable record.

## Steps

1. Send the login JSON body:

```json
{"username":{"$ne":null},"password":{"$ne":null}}
```

2. Use the authenticated session to request `/browse?col=secrets`.
3. Extract the `POCTF{...}` value from the returned document.

## Reproduce

```bash
POCTF_SESSION='<platform session value>' python3 solve.py
```

## Flag

POCTF{78.1486.b9f0ea9472b37d7e.R3OGUYYUPKB4AFMZQF2VRU2BHR}
