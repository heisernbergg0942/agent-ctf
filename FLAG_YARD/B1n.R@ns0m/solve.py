#!/usr/bin/env python3
"""FLAG_YARD / B1n.R@ns0m (Reversing, medium, by SAFCSP).

The shipped .exe is the *ransomware encryptor*: it reads ``secretinfo.txt`` and
writes ``secretinfo.EX``.  For every plaintext character at 1-based index ``i``
it does:

    c        = ord(char)
    digits   = ""                                   # for b = 7..0 (MSB first)
               if bit b of c is set: digits += str(7 - b)
    N        = int(digits)                          # decimal concatenation
    emit      str(N * i) + "??"

so each ciphertext token is ``N_i * i``.  Decryption divides by the index and
sets bit ``(7 - d)`` for every decimal digit ``d`` of the quotient.

Usage:
    python3 solve.py [secretinfo.EX]

With no argument it defaults to ``extracted/secretinfo.EX`` next to this file.
Prints the recovered flag and re-encrypts it to prove a byte-identical match
against the evidence file.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def decode(text: str) -> str:
    """Invert the digit-position/base-8 bitmask encoding."""
    tokens = [t for t in text.split("??") if t.strip()]
    out = []
    for i, tok in enumerate(tokens, start=1):
        n = int(tok)
        q, r = divmod(n, i)
        if r:  # every token must be an exact multiple of its 1-based index
            raise ValueError(f"token {i} = {n} is not divisible by {i}")
        c = 0
        for d in str(q):
            c |= 1 << (7 - int(d))
        out.append(chr(c))
    return "".join(out)


def encode(plain: str) -> str:
    """Encoder as implemented by B1n.R@ans0m.exe — used only for verification."""
    toks = []
    for i, ch in enumerate(plain, start=1):
        c, digits = ord(ch), ""
        for b in range(7, -1, -1):          # MSB first
            if (c >> b) & 1:
                digits += str(7 - b)
        toks.append(str(int(digits) * i))
    return "??".join(toks) + "??"


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "extracted" / "secretinfo.EX"
    text = path.read_text(errors="strict")
    flag = decode(text)

    print(f"[*] evidence : {path}")
    print(f"[*] tokens   : {len([t for t in text.split('??') if t])}")
    print(f"[*] plaintext: {flag}")

    ok = encode(flag) == text
    print(f"[*] round-trip re-encrypt byte-identical: {ok}")
    if not ok:
        print("[-] verification FAILED")
        return 1

    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
