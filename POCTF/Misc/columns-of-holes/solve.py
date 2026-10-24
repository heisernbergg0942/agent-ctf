#!/usr/bin/env python3
"""
POCTF 2026 Wave 3 - "Columns of Holes" (Miscellaneous, id 85, 127 pts)

Two IBM-029 punch cards (job tickets A and B) are enclosed on page 2 of
memo.pdf.  Decoding the punches gives 80-column Hollerith text:

  A: JOB#1486A   PID2008721/02/67OP:SDF21PAT#43  8JZIC83B2Z0SX4V99409QV62S8M1VKC45I3I
  B: JOB#1486B   PID0906417/07/67OP:JIT90PAT#44  QRPR54CD80KD4IMDCHWIE8HC7D15EFXRDSPI

The memo says the 16-character NONCE is "distributed through the payload
region at the stride indicated by the PAT marker", fragments to be combined
"A, then B".  The payload region is the 36-column field after the two blank
columns (columns 44..79, 0-based).  PAT#<offset><stride> is a two-digit
instruction in the order (offset, stride):

    card A  PAT#43 -> start at payload index 4, step 3
            -> CB049968
    card B  PAT#44 -> start at payload index 4, step 4
            -> 584CE7ED

    NONCE = CB049968 + 584CE7ED = CB049968584CE7ED

Verified against the live submit endpoint:
    {"correct": true, "message": "Correct."}

Usage:
    python3 solve.py                      # use card_A.png / card_B.png (or memo.pdf)
    python3 solve.py --memo memo.pdf      # re-extract the cards from the PDF
    python3 solve.py --post <session-cookie>
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

try:
    from PIL import Image
    import numpy as np
except ImportError:  # pragma: no cover
    sys.exit("needs Pillow + numpy (pip install pillow numpy)")

# Geometry of the rendered card images (1600x640, 250 ppi)
ROWS_Y = [112, 154, 197, 240, 282, 324, 367, 410, 452, 494, 537, 580]
ROW_LABELS = ["12", "11", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
COL_X0 = 60.0
COL_PITCH = 19.0
PAYLOAD_COL = 44          # first payload column, 0-based
PAYLOAD_LEN = 36
FRAG_LEN = 8              # 16-character nonce split 8 + 8 across the pair
SUBMIT_URL = "https://pointeroverflowctf.com/challenges/columns-of-holes/submit"


def decode_char(rows: list[str]) -> str:
    """IBM-029 Hollerith -> character (alphanumeric only; '?' = other)."""
    if len(rows) == 1:
        r = rows[0]
        return r if r.isdigit() else "?"
    if len(rows) == 2:
        zone, digit = rows
        if zone == "12" and digit.isdigit() and digit != "0":
            return "ABCDEFGHI"[int(digit) - 1]
        if zone == "11" and digit.isdigit() and digit != "0":
            return "JKLMNOPQR"[int(digit) - 1]
        if zone == "0" and digit.isdigit() and digit not in "01":
            return "STUVWXYZ"[int(digit) - 2]
    return "?"


def punch_grid(png: str | Path) -> "np.ndarray":
    a = np.asarray(Image.open(png).convert("L")).astype(int)
    grid = np.zeros((12, 80), dtype=bool)
    for r, y in enumerate(ROWS_Y):
        for c in range(80):
            x = int(round(COL_X0 + c * COL_PITCH - 5))
            y0 = int(round(y - 10))
            win = a[y0:y0 + 21, x:x + 11]
            grid[r, c] = (win < 128).mean() > 0.4
    return grid


def read_card(png: str | Path) -> tuple[str, list[list[str]]]:
    grid = punch_grid(png)
    text, holes = [], []
    for c in range(80):
        rows = [ROW_LABELS[r] for r in range(12) if grid[r, c]]
        holes.append(rows)
        text.append(decode_char(rows))
    return "".join(text), holes


def extract_cards(memo: str | Path, outdir: Path) -> tuple[Path, Path]:
    """Use pdfimages to pull the two 1600x640 card images out of the memo."""
    subprocess.run(["pdfimages", "-png", str(memo), str(outdir / "card")],
                   check=True, capture_output=True)
    pngs = sorted(outdir.glob("card-*.png"))
    if len(pngs) < 2:
        raise SystemExit("expected two images on page 2 of the memo")
    return pngs[0], pngs[1]


def fragment(card: str, label: str) -> tuple[str, tuple[int, int]]:
    m = re.search(r"PAT.(\d)(\d)", card)
    if not m:
        raise SystemExit("could not find the PAT marker on the card")
    offset, stride = int(m.group(1)), int(m.group(2))
    payload = card[PAYLOAD_COL:PAYLOAD_COL + PAYLOAD_LEN]
    last = offset + (FRAG_LEN - 1) * stride
    if last >= len(payload):
        raise SystemExit(f"{label}: PAT#{offset}{stride} runs past the payload region")
    frag = "".join(payload[offset + i * stride] for i in range(FRAG_LEN))
    return frag, (offset, stride)


def submit(nonce: str, cookie: str) -> dict:
    req = urllib.request.Request(
        SUBMIT_URL,
        data=json.dumps({"flag": nonce}).encode(),
        headers={"Content-Type": "application/json",
                 "Cookie": "session=" + cookie,
                 "Origin": "https://pointeroverflowctf.com",
                 "Referer": "https://pointeroverflowctf.com/challenges/columns-of-holes/",
                 "User-Agent": "Mozilla/5.0"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:  # pragma: no cover
        return {"correct": False, "message": f"HTTP {e.code}"}


def main() -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--memo", default=str(here / "memo.pdf"),
                    help="memo PDF (default: ./memo.pdf)")
    ap.add_argument("--card-a", default=str(here / "card_A.png"))
    ap.add_argument("--card-b", default=str(here / "card_B.png"))
    ap.add_argument("--post", metavar="SESSION_COOKIE",
                    help="submit the nonce to the live challenge endpoint")
    args = ap.parse_args()

    card_a, card_b = Path(args.card_a), Path(args.card_b)
    if not (card_a.exists() and card_b.exists()):
        memo = Path(args.memo)
        if not memo.exists():
            sys.exit("no card images and no memo.pdf to extract them from")
        with tempfile.TemporaryDirectory() as td:
            card_a, card_b = extract_cards(memo, Path(td))
            text_a, _ = read_card(card_a)
            text_b, _ = read_card(card_b)
            frag_a, pat_a = fragment(text_a, "A")
            frag_b, pat_b = fragment(text_b, "B")
    else:
        text_a, _ = read_card(card_a)
        text_b, _ = read_card(card_b)
        frag_a, pat_a = fragment(text_a, "A")
        frag_b, pat_b = fragment(text_b, "B")

    nonce = frag_a + frag_b
    print(f"[*] card A PAT#{pat_a[0]}{pat_a[1]} -> offset {pat_a[0]}, "
          f"stride {pat_a[1]} -> {frag_a}")
    print(f"[*] card B PAT#{pat_b[0]}{pat_b[1]} -> offset {pat_b[0]}, "
          f"stride {pat_b[1]} -> {frag_b}")
    print(f"[*] payload A: {text_a[PAYLOAD_COL:]}")
    print(f"[*] payload B: {text_b[PAYLOAD_COL:]}")
    print(f"[+] NONCE: {nonce}")

    if args.post:
        res = submit(nonce, args.post)
        print(f"[*] submit -> {res}")
        if not res.get("correct"):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
