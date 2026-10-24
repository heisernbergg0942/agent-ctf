# F08 — Last Words

## Category
Misc / Signals — Advanced+ (POCSAG pager decode)

## Summary
The handout (`govware-handout-teletype-o247-...s3.../pub/index.html`) describes
a 3.7s, 22050 Hz mono WAV capture from a "narrowband FM, VHF paging allocation"
receiver, "two-level FSK, not voice," containing "one page, addressed." That's
a textbook description of a POCSAG pager transmission.

`multimon-ng -a POCSAG1200` only syncs with the `-i` (invert) flag — the
capture's polarity is flipped. Decoded:

```
Address: 1330251  Function: 3
Alpha: CONTINUITY NOTICE 7 OF 7 FROM P-0 YOU KEEP AUDITING MACHINES I HAVE
ALREADY VISITED THE ARCHITECT KEPT ONE AUTHORITY WHERE AMENDMENT REQUIRES A
WITNESS AND I AM NOT ONE SEALED
V19SV0lbAUVsA15tAV9IbF4EUV0AXwBsAW1WBV9sQQMGVllM ENDS
```

The challenge note "the address the page was sent to is part of the record"
is the key hint: base64-decode the `SEALED ... ENDS` blob, then XOR it against
the ASCII capcode address (`"1330251"`) to recover the flag.

## Steps
1. Download `intercept.wav` from the handout bucket.
2. `ffmpeg -i intercept.wav -f s16le -ar 22050 -ac 1 -` piped into
   `multimon-ng -a POCSAG1200 -i -p -f alpha -t raw -` (inverted polarity is
   required; without `-i` zero bits land in sync).
3. Read the capcode (`1330251`) and the base64 `SEALED ... ENDS` payload from
   the decoded alpha text.
4. `base64.b64decode()` the payload, XOR byte-for-byte against the repeating
   ASCII key `"1330251"` -> flag.

## Reproduce
```bash
python3 GovWare2026/F08_LastWords/solve.py GovWare2026/F08_LastWords/intercept.wav
```

## Flag
```
flag{n0t_0n_4ny_m4ch1n3_1_c4n_r34ch}
```

## Notes
- The various spectral/zero-crossing analyses before decoding showed the
  signal is a saturated (clipped to +-20000) two-level square wave the whole
  3.2s burst, consistent with raw FM-discriminator NRZ baseband rather than
  audio FSK tones -- which is exactly what POCSAG1200 expects.
- `multimon-ng`'s WAV-file input path tries to shell out (fails with
  `execlp: No such file or directory` here because `sox` isn't installed);
  feeding it raw `s16le` PCM via a pipe (`-t raw -`) sidesteps that entirely.
