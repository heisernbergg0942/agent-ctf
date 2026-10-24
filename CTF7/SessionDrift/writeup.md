# Session Drift

## Category

Web

## Summary

The portal stores the authorization role in its Flask signed session cookie.
`/robots.txt` discloses a backup directory which contains
`/static/backup/config.py.bak`. That file leaks a staging `SECRET_KEY` and
explicitly says it was reused from the dev box. The live server accepts a
session signed with that key, so a cookie whose payload changes Alice's role
from `user` to `admin` unlocks the dashboard report.

## Steps

1. Log in as `alice` / `password123` and decode the `session` cookie. Its
   payload is `{"role":"user","username":"alice"}`.
2. Request `/robots.txt`; it contains `Disallow: /static/backup/`.
3. Recover the signing key from `/static/backup/config.py.bak`.
4. Generate a standard Flask session with `{"username":"alice","role":"admin"}`
   using the leaked key and send it as the `session` cookie to `/dashboard`.

## Reproduce

```bash
python3 CTF7/SessionDrift/solve.py http://2.31.70.16:5100
```

## Flag

crest{s3ss10n_dr1ft_s3cr3t_reuse}
