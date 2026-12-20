#!/usr/bin/env python3
"""Demodulate Silent Resonance's ultrasonic binary-FSK data stream."""

import argparse
import io
import re
import wave
import zipfile
from pathlib import Path

import numpy as np


FLAG_RE = re.compile(rb"AJCCBC\{[^}]+\}")
PREAMBLE = b"\xaa\x55"


def demodulate(wav_data: bytes) -> tuple[bytes, int]:
    with wave.open(io.BytesIO(wav_data), "rb") as recording:
        if recording.getnchannels() != 1 or recording.getsampwidth() != 2:
            raise ValueError("expected 16-bit mono PCM")
        rate = recording.getframerate()
        samples = np.frombuffer(recording.readframes(recording.getnframes()), "<i2").astype(float)

    start, stop = int(2.0 * rate), int(24.08 * rate)
    symbol_samples = int(0.020 * rate)
    stream = samples[start:stop]
    if len(stream) % symbol_samples:
        raise ValueError("anomaly duration is not an integral number of symbols")

    time = np.arange(symbol_samples) / rate
    reference_19k = np.exp(-2j * np.pi * 19000 * time)
    reference_20k = np.exp(-2j * np.pi * 20000 * time)
    bits = [
        int(abs(reference_20k @ block) > abs(reference_19k @ block))
        for block in stream.reshape(-1, symbol_samples)
    ]
    raw = bytes(
        sum(bit << (7 - index) for index, bit in enumerate(bits[offset : offset + 8]))
        for offset in range(0, len(bits), 8)
    )
    return raw, rate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "bundle",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("silent-resonance.zip"),
    )
    args = parser.parse_args()
    with zipfile.ZipFile(args.bundle) as archive:
        wav_name = next(name for name in archive.namelist() if name.endswith(".wav"))
        raw, rate = demodulate(archive.read(wav_name))

    if not raw.startswith(PREAMBLE):
        raise ValueError(f"unexpected FSK frame preamble: {raw[:2].hex()}")
    payload_length = int.from_bytes(raw[2:4], "big")
    payload = raw[4 : 4 + payload_length]
    flag = FLAG_RE.search(payload)
    if not flag:
        raise ValueError("token missing from FSK payload")

    print(f"[+] PCM rate: {rate} Hz; FSK mapping: 19 kHz=0, 20 kHz=1")
    print(f"[+] Frame: preamble={raw[:2].hex()}, payload length={payload_length}")
    print(f"[+] FLAG: {flag.group().decode()}")


if __name__ == "__main__":
    main()
