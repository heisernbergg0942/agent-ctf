#!/usr/bin/env python3
"""
POCTF 2026 Wave 4 - "A Peculiar Game" (Miscellaneous, 137 pts)

The "game" is not chess. Every destination square lies on rank 3 or 4, and the
piece/rank pattern is fixed (rank 3 = knight capture, rank 4 = quiet pawn move).
Each move therefore carries one 4-bit nibble:

    value = 2 * file_index(a=0 ... h=7) + (rank - 3)

i.e. the file selects the high three bits and the rank bit is the low bit.
16 moves -> 16 nibbles -> the team's 16-hex NONCE.

The intended reading was verified live against the platform (the challenge's
submit endpoint returned correct=true for the recovered nonce).

Usage:
    python3 solve.py vienna-monthly-1486.pdf
"""
from __future__ import annotations

import re
import subprocess
import sys

FILES = "abcdefgh"
MOVE_RE = re.compile(r"\b(?:[KQRBN]x?[a-h][1-8]|[a-h][1-8])(?:=[QRBN])?[+#]?\b")


def movetext(pdf_path: str) -> str:
    out = subprocess.run(
        ["pdftotext", pdf_path, "-"],
        check=True, capture_output=True, text=True,
    ).stdout
    start = out.index('[ECO "?"]')
    end = out.index("1/2-1/2", start)
    return out[start:end]


def parse_moves(text: str) -> list[str]:
    text = re.sub(r"\d+\.", " ", text)
    return MOVE_RE.findall(text)


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "vienna-monthly-1486.pdf"
    moves = parse_moves(movetext(path))
    print(f"[*] {len(moves)} moves: {' '.join(moves)}")
    if len(moves) != 16:
        raise SystemExit(f"expected 16 moves, parsed {len(moves)}")

    nibbles = []
    for mv in moves:
        dest = re.search(r"([a-h])([1-8])", mv)
        file_c, rank_c = dest.group(1), dest.group(2)
        f, r = FILES.index(file_c), int(rank_c)
        if r not in (3, 4):
            raise SystemExit(f"unexpected rank in {mv!r}")
        # Correct mapping: file = high 3 bits, rank bit = low bit.
        value = 2 * f + (r - 3)
        nibbles.append(value)
        # Corroboration: rank 3 moves are knight captures, rank 4 are pawn pushes.
        if r == 3 and not mv.startswith("Nx"):
            print(f"[!] rank-3 move {mv} is not a knight capture")
        if r == 4 and (mv.startswith("N") or "x" in mv):
            print(f"[!] rank-4 move {mv} is not a quiet pawn move")

    nonce = "".join(format(v, "x") for v in nibbles)
    print(f"[*] nibbles: {nibbles}")
    print(f"[+] NONCE: {nonce}")
    print(f"[+] FLAG: POCTF{{{nonce}}}")


if __name__ == "__main__":
    main()
