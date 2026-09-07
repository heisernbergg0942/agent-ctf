# paper-2

## Category
Web

## Summary
The application lets users upload arbitrary files, stores them in Redis, and asks a Chrome bot to visit an uploaded page. The bot receives a random `secret` cookie, mirrors that value into Redis for 60 seconds, then exposes the flag only when `/flag?secret=<secret>` is called with the exact value.

The bug is in `/secret`: it reflects the cookie value into both the page body and a `body[secret="..."]` attribute. JavaScript is blocked by CSP and Chrome policy blocks navigation away from `https://web`, but CSS still evaluates attribute selectors and may trigger same-origin resource loads. By combining CSS selectors with Redis' `allkeys-lru` eviction policy, we can infer which selectors matched the bot's secret, reconstruct the 32-character hex secret, and submit it to `/flag`.

## Steps
1. Read `index.ts` and identify the important routes:
   - `/upload` stores attacker-controlled content in Redis as `file|<id>`.
   - `/paper/<id>` serves uploaded content with the attacker-provided MIME type.
   - `/visit/<id>` launches the bot on an uploaded same-origin paper.
   - `/secret?payload=...` reflects the bot cookie as `<body secret="<secret>">`.
   - `/flag?secret=...` returns the flag only for the current Redis secret and consumes that secret with `getdel`.
2. Abuse CSS selectors such as `body[secret^="a"]`, `body[secret$="f"]`, and `body[secret*="ab"]`.
3. For each hypothesis, upload a Redis marker file and a CSS rule that conditionally references that marker in `background-image`.
4. Fill Redis near its 512 MB limit, launch the bot, wait for Chrome to load the CSS, then upload more filler files.
5. Matching marker files are recently touched by the bot and are more likely to survive LRU eviction.
6. Probe marker IDs, score surviving prefix/suffix/bigram evidence, decode the most likely 32-hex-character secret, then submit a single `/flag` request.

## Reproduce
Run the maintained solver against the active instance:

```bash
python3 solve_v2.py --target https://lonely-island.picoctf.net:53074 --attempts 10
```

The older solver is also present:

```bash
python3 solve.py
```

Connectivity check used during this session:

```bash
curl -k -sS -D /tmp/paper2_headers.txt --max-time 10 https://lonely-island.picoctf.net:53074/
```

Current result for the provided endpoint:

```text
curl: (7) Failed to connect to lonely-island.picoctf.net port 53074
```

## Flag
Not recovered in this run because `https://lonely-island.picoctf.net:53074` is currently unreachable from the workspace. Status: partial, exploit path and reusable solver are present.
