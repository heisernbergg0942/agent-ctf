#!/usr/bin/env python3
"""
The Apparatus, The Rapping (POCTF 2026, Steganography) solver.

The WAV is a seance recording: low-frequency knocks over a noise bed. The
knocks are Morse with a clean 3:1 timing ratio:

    dot   ~0.079 s        dash  ~0.235 s
    intra-letter gap ~0.080 s   letter gap ~0.243 s

Decode the knock train and wrap the resulting 16-char token in POCTF{}.

Usage:
    python3 solve.py seance-recording-1486.wav
"""

import sys
import wave

import numpy as np

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
}


def bursts(path):
    w = wave.open(path, "rb")
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    win = max(1, int(0.005 * sr))
    env = np.sqrt(np.convolve(x * x, np.ones(win) / win, "same"))
    active = env > max(np.percentile(env, 99) * 0.15, 1e-3)
    out, i = [], 0
    while i < len(active):
        if active[i]:
            j = i
            while j < len(active) and active[j]:
                j += 1
            out.append((i / sr, (j - i) / sr))
            i = j
        else:
            i += 1
    return out


def decode(path):
    runs = bursts(path)
    if len(runs) < 2:
        raise SystemExit("no knocks found")
    dot = np.median([d for _, d in runs if d < 0.15])
    groups, cur = [], ""
    for k, (t, d) in enumerate(runs):
        cur += "." if d < dot * 2 else "-"
        gap = runs[k + 1][0] - (t + d) if k + 1 < len(runs) else 99.0
        if gap > dot * 2:
            groups.append(cur)
            cur = ""
    if cur:
        groups.append(cur)
    text = "".join(MORSE.get(g, "?") for g in groups)
    return text, groups, dot


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "seance-recording-1486.wav"
    text, groups, unit = decode(path)
    print(f"[*] unit={unit*1000:.1f} ms, {len(groups)} symbols")
    print(f"[*] morse: {' '.join(groups)}")
    print(f"[+] FLAG: POCTF{{{text}}}")
    print(f"[*] nonce is lowercase hex on the platform: {text.lower()}")
