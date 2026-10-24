#!/usr/bin/env python3
"""
POCTF 2026 Wave 2 - "The Disassembled Mind" (REV-118)

The .pyc (CPython 3.13) defines check():

    enc1 = <59-byte blob>      # used
    _a   = <59-byte blob>      # decoy: stored, never loaded
    enc2 = <59-byte blob>      # used
    key2 = <59-byte blob>      # used
    _b   = <59-byte blob>      # decoy: stored, never loaded
    for i in range(len(enc1)):
        computed[i] = enc1[i] ^ enc2[i] ^ key2[i]
    return user_input.encode(...) == bytes(computed)

So the flag is the byte-wise XOR of the three live constants; the two dead
ones are never read (confirmable from the bytecode's LOAD_FAST set).

Run with a Python matching the .pyc magic (here 3.13): python3.13 solve.py <pyc>
"""
import dis
import marshal
import sys

HDR = 16  # .pyc header since 3.7


def blob_consts(fn):
    """Return {local_name: bytes} for the bytes constants stored by fn."""
    order, names = [], []
    ins = list(dis.get_instructions(fn))
    for a, b in zip(ins, ins[1:]):
        if a.opname == "LOAD_CONST" and isinstance(a.argval, bytes) \
                and b.opname == "STORE_FAST":
            order.append(b.argval)
    consts = {n: v for n, v in zip(order, [i.argval for i in ins
                                          if isinstance(i.argval, bytes)])}
    return consts


def used_names(fn):
    used = set()
    for ins in dis.get_instructions(fn):
        if ins.opname in ("LOAD_FAST", "LOAD_FAST_CHECK"):
            used.add(ins.argval)
        elif ins.opname == "LOAD_FAST_LOAD_FAST":
            used.update(ins.argval)
    return used


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "program-team-1486.pyc"
    data = open(path, "rb").read()
    print(f"[*] {path}: magic {data[:4].hex()}, header {HDR} B")
    top = marshal.loads(data[HDR:])
    fns = [c for c in top.co_consts if hasattr(c, "co_code")]
    target = next((c for c in fns if c.co_name == "check"), fns[-1])
    print(f"[*] function {target.co_name!r}: "
          f"{len(target.co_consts) - 1 - 4} scalar consts + 5 blobs")

    consts = blob_consts(target)
    used = used_names(target)
    live, dead = {}, {}
    for name, blob in consts.items():
        (live if name in used else dead)[name] = blob
    print(f"[*] live constants  ({len(live)}): {list(live)}")
    print(f"[*] dead constants  ({len(dead)}): {list(dead)}  <- never loaded")

    blobs = list(live.values())
    if len(blobs) != 3:
        sys.exit(f"[-] expected 3 live blobs, got {len(blobs)}")
    out = bytes(a ^ b ^ c for a, b, c in zip(*blobs))
    flag = out.decode("ascii", "replace")
    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
