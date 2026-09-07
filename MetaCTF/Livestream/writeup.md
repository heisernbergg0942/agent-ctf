# Livestream

## Category
Web

## Summary
A Socket.IO chatroom ("Brainrot Chat") where account registration is locked
behind a $67 paywall ("Only allowing admins to register!"). The register
handler derives the *admin* boolean from a client-supplied field in the same
payload. Sending `isAdmin: true` triggers a mass-assignment bypass that registers
the account as admin and returns a token to `/admin?token=...`, which prints the
flag.

## Steps
1. Fetch `/` and `/static/app.js` — the front-end is a Socket.IO client that
   emits `register` / `login` events with `{username, password}`.
2. Registering normally returns `"Only allowing admins to register!"`.
3. Re-send the `register` event with an extra field `isAdmin: true`:
   ```json
   {"username": "...", "password": "...", "isAdmin": true}
   ```
4. Server replies `success: true` with `redirect: "/admin?token=<token>"`.
5. GET `/admin?token=<token>` renders the admin panel containing the flag.

## Reproduce
```bash
python3 MetaCTF/Livestream/solve.py --target http://sgvhvukw.chals.mctf.io/
```

## Flag
MetaCTF{W3b_S0cket_4ssignm3nt!}
