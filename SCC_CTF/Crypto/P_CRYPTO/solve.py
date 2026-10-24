#!/usr/bin/env python3
"""
P_CRYPTO - Disk 1331  (Sentinel Directorate / WARDEN)

A C64/1541 "disk" page holds two intercepts (XMIT.A = C1, XMIT.B = C2) taken
on the same circuit under the SAME scrambler key, plus a sealed token
(SEALED). Because the key (keystream) is reused, XORing the two ciphertexts
cancels it:  C1 ^ C2 = P1 ^ P2.  A crib on either plaintext recovers the
keystream, which then unseals SEALED.

This script:
  1. loads the arrays from the saved page,
  2. validates the two-time-pad crib,
  3. recovers the session keystream from the known plaintext prefix,
  4. unseals SEALED and prints the clearance token.

Usage:
    python3 solve.py [disk_1331.html]
"""
import re
import sys

HTML = sys.argv[1] if len(sys.argv) > 1 else "disk_1331.html"
html = open(HTML, encoding="latin-1").read()


def array(name):
    m = re.search(r"var " + name + r"=\[([0-9,\s]+)\]", html)
    return [int(x) for x in m.group(1).split(",")]


C1 = array("C1")        # XMIT.A
C2 = array("C2")        # XMIT.B
SEALED = array("SEALED")  # sealed token, same session keystream
KEYOLD = array("KEYOLD")  # SK-0009-4ADF, superseded (old key)


def tox(ch):
    """Plaintext character -> C64 screen code (A-Z = 1..26, digits as ASCII)."""
    if ch == " ":
        return 32
    if "A" <= ch <= "Z":
        return ord(ch) - 64
    return ord(ch)


def tostr(v):
    if 1 <= v <= 26:
        return chr(64 + v)
    if v == 32:
        return " "
    if 48 <= v <= 57:
        return chr(v)
    if v == 95:
        return "_"
    return "."


# --- two-time pad: P1 ^ P2 == C1 ^ C2, so a crib on P1/P2 gives the keystream.
# Prefix recovered by crib-dragging (the bugle-call opening of each intercept):
#   P1 = "NIGHT DESK INTERCEPT 0009   OUTBOUND FROM ..."
#   P2 = "DIRECTORATE OPS BULLETIN TO ALL CHANNEL WATCH OFFICERS ..."
P1_PREFIX = "NIGHT DESK INTERCEPT 0009   OUTBOUND FRO"   # 40 chars
K = [C1[i] ^ tox(P1_PREFIX[i]) for i in range(40)]

# sanity: the same keystream must satisfy C2 ^ K == P2
P2_PREFIX = "DIRECTORATE OPS BULLETIN TO ALL CHANNEL "  # 40 chars
assert [C2[i] ^ K[i] for i in range(40)] == [tox(c) for c in P2_PREFIX], \
    "two-time-pad crib is inconsistent"

# Unseal the token with the SAME keystream as the intercepts.
token = [SEALED[i] ^ K[i] for i in range(40)]
clearance = "".join(tostr(v) for v in token).rstrip()

# The stale key yields a planted hint, not the clearance (key-reuse decoy).
stale = "".join(tostr(v) for v in (SEALED[i] ^ KEYOLD[i] for i in range(40))).rstrip()

print(f"[*] intercept keystream K[:16] = {K[:16]}")
print(f"[*] decoy plaintext under KEY.OLD : {stale!r}")
print(f"[*] clearance token               : {clearance!r}")

# token is stored uppercase in C64 screen codes; the platform flag is lowercase
flag = "flag{" + clearance.lower() + "}"
print(f"[+] FLAG: {flag}")
