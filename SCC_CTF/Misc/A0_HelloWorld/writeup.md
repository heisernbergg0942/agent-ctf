# A0 — Hello World (Boot the World)

## Category
Misc / Intro

## Summary
The onboarding terminal serves an Apple-II-style INTEGER BASIC emulator. The
welcome flag is embedded in the `HELLO` program's `PRINT` statement at line
320. An HTML comment advertises a stale staging handle and warns to verify it,
and a linked `crash.js` plus a decoy `FLAG{...}` are distractions.

## Steps
1. Fetch `http://ec2-34-219-214-82.us-west-2.compute.amazonaws.com/intro/`.
2. Read the inline JavaScript; the `HELLO` program contains:
   `320: PRINT "    flag{h3ll0_w0rld_97f0c7b27e}"`.
3. Disregard the HTML-comment decoy `flag{st4g1ng_cl34n}` ("verify before
   relying on it").

## Reproduce
```bash
curl -s http://ec2-34-219-214-82.us-west-2.compute.amazonaws.com/intro/ \
  | grep -oE 'flag\{[^}]*\}'
```

## Flag
`flag{h3ll0_w0rld_97f0c7b27e}`
