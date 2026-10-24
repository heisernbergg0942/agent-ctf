# Velocity

## Category
Steganography (POCTF 2026 — Wave 4, 137 pts) — MIDI velocity covert channel

## Summary
A bare format-0 Standard MIDI File (1 track, 480 ppqn, ~30 s) containing an
"étude in C" — 64 note-on events walking the C-major scale. The *music* is
cover. The **velocity** (loudness) of each note is binary:

```
velocity 96 (forte)  -> bit 1
velocity 48 (piano)  -> bit 0
```

64 bits in time order, MSB-first, 4 bits per nibble → a 16-character hex nonce.

## Steps
1. `file` → Standard MIDI data, format 0, 1 track, 480 ppqn (SMF header is
   `MThd`, 6-byte header, then one `MTrk` chunk of 626 bytes).
2. Parse the track (delta-time varints + note-on/note-off + meta), handling
   running status. Meta events are only tempo (`0x51`, 96 bpm), time signature
   (`0x58`, 4/4), key signature (`0x59`, C major), track name
   `"Etude in C - draft"`, end-of-track — nothing hidden.
3. Count note-ons: exactly **64**, and their velocities take only two values:
   `{48, 96}`. Note-off velocities mirror the same values (no second channel).
4. Map 96→1, 48→0 and read the 64 bits in order:
   ```
   1001 1100 0100 1100 0100 1011 0101 1110
   1100 1110 1001 0001 0011 1011 1000 1000
   ```
5. Convert each nibble: `9 C 4 C 4 B 5 E C E 9 1 3 B 8 8`.

## Reproduce
```bash
cd POCTF/Sten/4
python3 solve.py etude-in-c-1486.mid
```
Minimal one-liner (any MIDI library or DAW also shows this — sort the notes by
time and look at the velocity column in the event list):
```python
# velocities in time order -> bits -> nibbles
```
MIDI SHA-256: `dc4cb6fe1400b6fbb06670cb17a1871fe0b18cc56c459aab7f086ee2b6bedf46`

## Flag
`POCTF{9c4c4b5ece913b88}`

Nonce: `9c4c4b5ece913b88` (uppercase form `9C4C4B5ECE913B88`)

**Platform: accepted (lowercase, confirmed by operator).**

**Case matters.** MIDI velocities only encode bits, so the nonce's case is not
carried by the file. Hex nonces in this event are generated lowercase
(`secrets.token_hex`), and the platform is case-sensitive — the same trap as
*The Apparatus, The Rapping* (`05457f35b9a90f59`, not `05457F35B9A90F59`).
Submit lowercase; if the platform rejects it, try uppercase.

## Notes
- The complement mapping (48→1, 96→0) yields `63B3B4A1316EC477`; 96→1 is the
  natural encoding (louder = 1, and the file's own tempo is 96 bpm) and is what
  the solver uses.
- Musical framing: the note numbers spell a plausible C-major étude
  (60-62-64-65-67-69-71-72 …) and the tempo/key-signature meta events make the
  file look like an ordinary draft — the payload only shows up if you sort by
  time and read the dynamics column.
- Detection heuristic: a real performance has a wide, continuous velocity
  distribution; exactly two values (or a small set) across an entire MIDI file
  is a strong covert-channel signal.
