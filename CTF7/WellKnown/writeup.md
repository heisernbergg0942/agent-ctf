# Well Known

## Category
Web (well-known metadata / security.txt disclosure)

## Summary
The marketing site advertises "security you can verify" and "standard
machine-readable security metadata". That points at the RFC 9116
`/.well-known/security.txt` file, which contains an internal disclosure canary
holding the flag.

## Steps
1. Browse `http://2.31.70.16:5400/`; the copy mentions machine-readable
   security metadata and responsible disclosure.
2. Request the standard well-known path:

   ```bash
   curl http://2.31.70.16:5400/.well-known/security.txt
   ```

3. The file returns RFC 9116 fields (`Contact`, `Expires`, `Encryption`,
   `Canonical`, `Policy`) plus the flag in a comment:

   ```
   # Internal disclosure canary (do not remove): crest{w3ll_kn0wn_s3cur1ty_txt}
   ```

`robots.txt`, `sitemap.xml`, `/.well-known/` and other well-known documents
(`gpc.json`, `assetlinks.json`, `apple-app-site-association`, `mta-sts.txt`,
`matrix/…`) all return 404 — `security.txt` is the only published document.

## Reproduce
```bash
python3 CTF7/WellKnown/solve.py http://2.31.70.16:5400
```

## Flag
```
crest{w3ll_kn0wn_s3cur1ty_txt}
```
