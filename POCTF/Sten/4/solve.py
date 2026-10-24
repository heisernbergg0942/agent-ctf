#!/usr/bin/env python3
"""
POCTF 2026 Wave 4 - "Velocity" (Steganography, 137 pts)

The MIDI file is an "étude in C" - 64 note-on events, all C-major scale, with
the loudness (velocity) carrying the payload:

    velocity 96 -> bit 1        velocity 48 -> bit 0

64 bits in time order, 4 bits per hex digit => 16-character hex nonce.

The file is a bare format-0 SMF (1 track, 480 ppqn), so this parses it directly
without external libraries.

Usage: python3 solve.py etude-in-c-1486.mid
"""
import struct
import sys

BIT_ON, BIT_OFF = 96, 48   # louder = 1


def parse_track(body):
    """Yield (delta, status, data1, data2) for channel events."""
    i = 0
    t = 0
    status = None
    while i < len(body):
        delta = 0
        while True:
            b = body[i]
            i += 1
            delta = (delta << 7) | (b & 0x7F)
            if not b & 0x80:
                break
        t += delta
        b = body[i]
        if b & 0x80:          # explicit status byte
            status = b
            i += 1
        hi = status & 0xF0
        if hi in (0x80, 0x90, 0xA0, 0xB0, 0xE0):
            d1, d2 = body[i], body[i + 1]
            i += 2
            yield t, status, d1, d2
        elif hi in (0xC0, 0xD0):
            i += 1
        elif status == 0xFF:   # meta
            i += 1            # meta type
            ln = 0
            while True:
                b = body[i]
                i += 1
                ln = (ln << 7) | (b & 0x7F)
                if not b & 0x80:
                    break
            i += ln
        elif status in (0xF0, 0xF7):  # sysex
            ln = 0
            while True:
                b = body[i]
                i += 1
                ln = (ln << 7) | (b & 0x7F)
                if not b & 0x80:
                    break
            i += ln
        else:
            raise ValueError(f"unhandled status {status:#x}")


def note_ons(path):
    d = open(path, "rb").read()
    assert d[:4] == b"MThd", "not a MIDI file"
    hlen = struct.unpack(">I", d[4:8])[0]
    fmt, ntrk, div = struct.unpack(">HHH", d[8:8 + hlen])
    pos = 8 + hlen
    evs = []
    while pos < len(d):
        cid = d[pos:pos + 4]
        ln = struct.unpack(">I", d[pos + 4:pos + 8])[0]
        if cid == b"MTrk":
            evs += [(t, s, a, b) for t, s, a, b in parse_track(d[pos + 8:pos + 8 + ln])]
        pos += 8 + ln
    return fmt, ntrk, div, [e for e in evs if (e[1] & 0xF0) == 0x90 and e[3] > 0]


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "etude-in-c-1486.mid"
    fmt, ntrk, div, ons = note_ons(path)
    print(f"[*] {path}: format {fmt}, {ntrk} track(s), {div} ppqn, "
          f"{len(ons)} note-ons, span {ons[-1][0]} ticks")
    vels = [v for _, _, _, v in ons]
    print(f"[*] distinct velocities: {sorted(set(vels))}")
    if len(ons) != 64:
        print(f"[-] expected 64 notes, got {len(ons)}")
    bits = [1 if v >= 72 else 0 for v in vels]
    print(f"[*] bits: {''.join(map(str, bits))}")
    nonce = ""
    for i in range(0, len(bits) - 3, 4):
        nonce += format(int("".join(map(str, bits[i:i + 4])), 2), "X")
    nonce = nonce[:16]
    print(f"[+] NONCE: {nonce}  (uppercase)")
    print(f"[+] NONCE: {nonce.lower()}  (lowercase - hex tokens are usually "
          f"generated lowercase)")
    print(f"[+] FLAG: POCTF{{{nonce.lower()}}}")
    print(f"[*] complement mapping (48=1) would give: "
          f"{''.join(format(15 - int(c, 16), 'X') for c in nonce)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
