# P_ENTRY — Entry Point

## Category
Web / Information Disclosure

## Summary
The WARDEN onboarding intranet is a stock Python `SimpleHTTP` server with
directory listing enabled and a leftover staging directory. The clearance token
is exposed in `/entry/ops/manifest.json`, reachable because `/entry/robots.txt`
advertises the path and no access control is applied.

## Steps
1. Fetch `/entry/`. It references `/assets/app.js` and `/assets/style.css`,
   which 404 at the site root but resolve as `/entry/assets/*` (the real
   relative location). `app.js` is a trivial decoy.
2. The HTML comment on `/entry/` contains a decoy
   `flag{cl34r4nc3_c4ch3d_l0c4l}` and says "go via the real endpoint."
3. Fetch `/entry/robots.txt`:
   ```
   Disallow: /ops/
   Disallow: /ops/manifest.json
   # SD-411: staging provisioning path. crawler-blocked, not access-controlled.
   ```
4. Directory listing for `/entry/ops/` shows `manifest.json`.
5. Fetch `/entry/ops/manifest.json` — returns the provisioning manifest with
   `"clearance_token": "flag{cl34r3d_288109402f}"` plus a WARDEN console URL.

## Reproduce
```bash
curl -s http://ec2-34-219-214-82.us-west-2.compute.amazonaws.com/entry/robots.txt
curl -s http://ec2-34-219-214-82.us-west-2.compute.amazonaws.com/entry/ops/manifest.json
# or:
python3 GovWare2026/P_ENTRY/solve.py
```

## Flag
`flag{cl34r3d_288109402f}`
