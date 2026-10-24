# Doomsday

## Category
Misc / Web

## Summary
The continuity panel's lamp test replaces its eight-digit countdown with four
frames of dot-and-dash marks. The page renders a dot with the four diagonal
segments and a dash with the middle horizontal segment. The live `/clock`
response supplies the four Morse strings for the current team, so decoding them
in display order reveals the required four-character answer.

## Steps
1. Read the panel JavaScript and locate `markFrames(symbols)`. It accepts only
   `.` and `-`, renders dots with `hkln`, and renders dashes with segment `g`.
2. Follow `poll()` to the read-only API request:
   `/clock?game=<game>&team=<team>&t=<token>`.
3. Read the live `marks` array for the team: `....-`, `.`, `..-.`, `-....`.
4. Decode the frames as Morse in order: `4`, `E`, `F`, `6`.

## Reproduce
```bash
python3 SCC_CTF/FinalRound/Misc/Doomsday/solve.py '<full panel URL>'
```

The script only performs the same read-only clock request as the panel. It does
not submit an answer or send anything to P-0.

## Flag
`4EF6`
