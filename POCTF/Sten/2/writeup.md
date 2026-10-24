# The Apparatus, The Rapping

## Category
Steganography (POCTF 2026 — Wave 3, 120 pts)

## Summary
`seance-recording-1486.wav` is 21.12 s of mono 22.05 kHz PCM: a noise bed with
low-frequency knocks. The knocks are **Morse code** with a clean 3:1 timing
ratio (dot 0.079 s, dash 0.235 s; intra-letter gap 0.080 s, letter gap 0.243 s).
74 knocks form 16 Morse groups of five elements each — i.e. 16 decimal/hex
digits — giving the 16-character nonce.

No second layer exists: the RIFF chunks are only `fmt `, `data` and a trailing
`LIST/INFO`; sample bit-planes 0–4 contain no container magic or payload; the
spectrogram shows only the knock bursts below ~250 Hz over broadband noise.

Chain: **envelope → burst detection → dot/dash classification → gap grouping →
Morse table**.

## Steps
1. Load the WAV (1 channel, 22050 Hz, 16-bit, 465,696 frames = 21.12 s).
2. Compute a 5 ms RMS envelope and threshold it (99th-percentile × 0.15) to
   isolate the knocks. Result: **74 bursts**.
3. Duration histogram is bimodal: 0.079 s (dot) vs 0.235 s (dash) — a 3:1
   ratio, so classify `< 0.15 s` = dot.
4. Gap histogram is bimodal: 0.080 s (intra-letter) vs 0.243 s (letter) — split
   groups on gaps `> 0.15 s`.
5. Decode each group through the Morse table.
6. Independently re-derive with a second detector (10 ms rectified-envelope
   smoothing, percentile-90 threshold) — same 74 bursts, same 16 groups, same
   string.

## Knock timeline (groups)
| # | Morse | char | | # | Morse | char |
|---:|---|---|---|---:|---|---|
| 1 | `-----` | 0 | | 9 | `-...` | B |
| 2 | `.....` | 5 | | 10 | `----.` | 9 |
| 3 | `....-` | 4 | | 11 | `.-` | A |
| 4 | `.....` | 5 | | 12 | `----.` | 9 |
| 5 | `--...` | 7 | | 13 | `-----` | 0 |
| 6 | `..-.` | F | | 14 | `..-.` | F |
| 7 | `...--` | 3 | | 15 | `.....` | 5 |
| 8 | `.....` | 5 | | 16 | `----.` | 9 |

Nonce: `05457F35B9A90F59`

## Reproduce
```bash
cd POCTF/Sten/2
python3 solve.py seance-recording-1486.wav
```
Output:
```text
[*] unit=79.4 ms, 16 symbols
[*] morse: ----- ..... ....- ..... --... ..-. ...-- ..... -... ----. .- ----. ----- ..-. ..... ----.
[+] FLAG: POCTF{05457F35B9A90F59}
```
Artifact SHA-256: `6d4abbe0f93618971e87c33139af6de922acb5ae99f295b518abc3bb8231c139`
(matches the briefing).

## Flag
`05457f35b9a90f59` (platform-confirmed) — or `POCTF{05457f35b9a90f59}`

**Platform: accepted.** The nonce is **lowercase hex**; case was the trap. Morse is
case-insensitive, so a solver naturally reports uppercase `05457F35B9A90F59`,
which a case-sensitive validator rejects (the challenge echoes "The signal does
not resolve. Listen again."). The token was almost certainly generated with
`secrets.token_hex(8)`, which emits lowercase, then encoded into Morse — so the
casing has to be inferred, not read.

## Ruled out (other stego layers)
- **RIFF chunks**: `fmt ` + `data` + `LIST/INFO` only; RIFF size equals file
  size, so nothing is appended after the container.
- **Bit planes 0–4** of the 16-bit samples: 58,212 bytes each; no `PNG`,
  `JPEG`, `ZIP`, `RIFF`, `ID3`, or `POCTF` magic; only incidental printable
  noise. (Prior session's `lsb0/1/2.wav` + `*_spec.png` were these planes.)
- **Spectrogram**: energy below ~250 Hz tracks the knock train; no text/image
  layer in the noise bed, no DTMF pairs, no periodic AM beyond the knock rhythm
  (high-pass envelope autocorrelation peaks at 0.32 s multiples = the Morse
  spacing itself).

## Case-file metadata (preserved)
```
LIST/INFO:
  IART  SEANCE.EXE
  INAM  Session Recording — Fragment II
  ICRD  1887-11-15
  ICMT  "We do not name what we call. What is called will answer to the
         calling itself."
```
"Fragment II" implies sibling fragments in the wider case thread (the same
SEANCE.EXE artefact family as the .pyc "Disassembled Mind" specimen), and the
1887-11-15 date ties to the LSSF Committee of Inquiry / "eighth session"
storyline from the forensics waves.
