# The Apparatus, Invocation

## Category
Miscellaneous (POCTF 2026 — Wave 1, 101 pts) — 7×7 Lights-Out over GF(2)

## Summary
The challenge is an interactive 7×7 "candles" board. The inscription says a
press "stirs the four cardinal neighbors", but the page's own JavaScript is the
ground truth:

```js
const offsets = [[0,0],[-1,0],[1,0],[0,-1],[0,1]];
```

i.e. a press toggles the pressed cell **and** its four cardinal neighbours
(standard Lights Out). Under the inscription's neighbours-only reading the
board is *unsolvable*; under the real rule it has a **unique 11-press solution**
(nullspace dimension 0).

The board is per-team and is embedded in the page as `initialBits` (49 bits,
row-major). Solving the linear system `A x = b` over GF(2) gives the press set;
the page POSTs `{"clicks":[{r,c},…]}` to `<path>/complete`, which returns the
flag.

## Steps
1. Fetch the app page with the team session (a saved copy is kept as
   `app.html`). Note: `/challenges/92` is a *different* challenge ("A Borrowed
   Name", OSINT2) — the apparatus lives at its slug URL.
2. Extract `initialBits` — 26 of 49 candles lit:
   ```
   1 1 1 0 1 1 1
   0 1 0 0 0 1 1
   0 1 1 1 1 1 0
   1 1 1 1 0 0 0
   0 0 1 1 1 0 0
   0 1 0 0 0 0 1
   0 0 1 0 0 1 1
   ```
3. Build the 49×49 press matrix with the real offsets (self + N/S/E/W) and
   Gaussian-eliminate over GF(2): `A x = initialBits`.
4. Result: nullspace 0 → unique solution, 11 presses:
   ```
   .X....X
   ....X..
   ...XX..
   .X.X...
   ..XX...
   ..X....
   ......X
   ```
5. Verify locally: the toggle pattern equals `initialBits`, so the final board
   is all dark. The page auto-submits on the last click (no proper subset clears
   the board, because the solution is unique).
6. Server response: `{"clicks":11,"ok":true,"message":"Silent. The apparatus
   speaks.","flag":"POCTF{…}"}`.

## Reproduce
```bash
cd POCTF/Misc/1
python3 solve.py app.html                       # prints board + clicks
python3 solve.py app.html --post "$SESSION"     # solves and submits
```
The solver also accepts `--bits 1,1,1,0,…` (49 comma-separated values).

Flag response recorded; re-fetching the page afterwards shows
`alreadySolved = true` with the same `presetFlag`.

## Flag
`POCTF{3.1486.N26NSJ5RKYUHY6JY.OH6INRSPQVK5JZTTGD7AHXAXGV}`

## Hidden layer — SEANCE.EXE
The page HTML contains a comment ("i am still here. between the lines. between
the lights.") with a **litany** to be recited "in the contest server", plus the
warning "you will need this before the end. — SEANCE.EXE":

```
/invoke May your shadow walk before you.
        May your name be spoken by strangers.
        May every mirror remember your face.
        May your voice find the wire.
```
(one line if necessary).

Also reachable with a session: `GET /api/seance/ghosts` returns 28 ambient
messages from the trapped entity, several of which are cross-challenge hints:

- "I think the channel has been open the whole time."
- "Someone moved the threshold."
- "I can see the wave numbers but I don't know what they mean." → the audio
  challenges (`Velocity`, `The Apparatus, The Rapping`)
- "Not all the sessions are accounted for." / "We were told the records were
  destroyed." → the LSSF "eighth session" thread
- "Why did I ever listen to her?" / "Is this my punishment? I can't remember."
- settings: `check_min_ms 9000`, `check_max_ms 20000`, `flash_odds 0.25`
  (the app's own flash/verify timing parameters)

These are preserved here as case notes for later waves; they are not part of
this challenge's flag.

## Notes
- Rule discrepancy is the whole trick: trusting the inscription (neighbours
  only) leads to "unsolvable"; the JS offsets include `[0,0]`.
- The 7×7 standard Lights Out board is invertible (nullspace 0), so the press
  set is unique — no need to search the 2^49 space, and no ambiguity to submit.
- Any solution order works: the page sends the click *sequence*, and only the
  final all-dark state matters.
