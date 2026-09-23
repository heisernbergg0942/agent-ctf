# LUDO: The Forbidden Six

## Category
Web / Client-Side Bypass

## Summary
A LUDO board where token #4 needs exactly a 6 to finish, but the client-side JS blocks winning moves. The server-side `/api/move` endpoint never enforces the restriction — it was purely a UI "house rule". Bypass the client, send the move directly to the API.

## Steps

1. Read `app.js` — the comment block at the top literally says the restriction lives ONLY in JavaScript and the backend was never told about it.
2. `validateMove()` blocks winning moves client-side, but `sendMove()` is unreachable through the UI when the move would win.
3. Call `/api/move` directly with `{"token":4,"dice":6}` — server accepts it and returns the flag.

```bash
# Reset first (game may already be in won state from earlier attempts)
curl -s -X POST 'https://ludo-the-forbidden-six.onrender.com/api/reset'

# Send winning move directly to the server
curl -s -X POST 'https://ludo-the-forbidden-six.onrender.com/api/move' \
  -H 'Content-Type: application/json' -d '{"token":4,"dice":6}'
```

## Flag
```
NullOrigin{tH3_c1ient_siD3_spe4ks_th3_TrUth}
```
