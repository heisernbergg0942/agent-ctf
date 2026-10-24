#!/usr/bin/env python3
"""FLAG_YARD / Covid-19 (Forensics, insane, by Flagyard).

Inputs (after `unzip chall.zip -d extracted/`):
    extracted/output.pcap      C2 traffic, 192.168.1.53 -> 192.168.1.54:9090
    extracted/svchosts.DMP     minidump of the beacon process (svchosts.exe)
    extracted/powershell.DMP   minidump of the stager (unused, decoy-ish)

Attack chain
------------
1. The beacon speaks JSON-over-HTTP:

       i=<md5>&data=base64({"GUID","Type","Meta","IV","EncryptedMessage","HMAC"})

   where EncryptedMessage = AES-CBC(plaintext) and
         HMAC            = HMAC-SHA256(key, ciphertext).

2. The FIRST message is a checkin carrying the agent's RSA-2048 public key.
   It is encrypted+MAC'd with a *stager* key that is hard-coded in the config
   blob and therefore recoverable from the dumped process image.

3. The server's reply to the checkin (272-byte ciphertext) is a 256-byte
   RSA-2048 blob: the *session* AES key, wrapped with the agent's public key.

4. Everything after the checkin uses that session key.  Rather than factoring
   RSA, we recover the raw 32-byte session key straight out of the beacon's
   memory: slide a 32-byte window over svchosts.DMP and keep the window whose
   HMAC-SHA256 reproduces the MAC of a known post-checkin message.  A false
   positive would need a 2^-256 collision, so any hit is the key.

5. Decrypt every message.  The operator's `flag` / `echo` tasking returns the
   flag in cleartext (and the same value base64-encoded in a neighbouring
   task), so both occurrences must agree.

Usage:
    python3 solve.py [--pcap P] [--dump D]

Requires `tshark` on PATH.
"""
import argparse
import base64
import hashlib
import hmac
import json
import re
import subprocess
import sys
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

HERE = Path(__file__).resolve().parent
EXTRACTED = HERE / "extracted"
# printable-only, so binary blobs (e.g. the PNG payload) cannot produce hit
FLAG_RE = re.compile(r"[A-Za-z0-9_]{3,24}\{[^}\s]{4,}\}")


# --------------------------------------------------------------------------- #
# PCAP parsing
# --------------------------------------------------------------------------- #
def tshark_messages(pcap: Path) -> list[dict]:
    """Return every C2 JSON blob, in frame order, from requests and responses."""
    out = subprocess.run(
        ["tshark", "-r", str(pcap), "-Y", "tcp.port==9090",
         "-T", "fields", "-e", "frame.number", "-e", "http.file_data"],
        capture_output=True, text=True, check=True).stdout
    msgs = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 2 or not parts[1].strip():
            continue
        frame = int(parts[0])
        body = bytes.fromhex(parts[1].strip()).decode("latin1")
        # request bodies carry data=<b64>; response bodies embed the same blob
        m = re.search(r"data=([A-Za-z0-9+/=]+)", body) or re.search(r"(eyJ[A-Za-z0-9+/=]{40,})", body)
        if not m:
            continue
        try:
            blob = json.loads(base64.b64decode(m.group(1)))
        except Exception:
            continue
        if "EncryptedMessage" in blob:
            msgs.append({"frame": frame, "json": blob})
    return msgs


def mac_ok(key: bytes, msg: dict) -> bool:
    ct = base64.b64decode(msg["json"]["EncryptedMessage"])
    mac = base64.b64decode(msg["json"]["HMAC"])
    return hmac.new(key, ct, hashlib.sha256).digest() == mac


def decrypt(key: bytes, msg: dict) -> bytes:
    j = msg["json"]
    ct = base64.b64decode(j["EncryptedMessage"])
    iv = base64.b64decode(j["IV"])
    return unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16)


# --------------------------------------------------------------------------- #
# Key recovery from the process dump
# --------------------------------------------------------------------------- #
def find_static_key(dump: bytes, msgs: list[dict]) -> bytes:
    """Hard-coded stager key: a 32-byte base64 literal in the config blob.

    The .NET string literals are stored as UTF-16LE in the dump, so both the
    narrow and the wide encoding are searched.
    """
    checkin = msgs[0]
    patterns = [rb"[A-Za-z0-9+/]{43}=", rb"(?:[A-Za-z0-9+/]\x00){43}=\x00"]
    for pat in patterns:
        for m in re.finditer(pat, dump):
            literal = m.group(0).replace(b"\x00", b"")
            try:
                k = base64.b64decode(literal)
            except Exception:
                continue
            if len(k) == 32 and mac_ok(k, checkin):
                return k
    raise RuntimeError("stager key not found in dump")


def scan_for_session_key(dump: bytes, target: dict) -> tuple[bytes, int]:
    """Slide a 32-byte window over the dump until HMAC(key, ct) matches.

    `target` is the first message the stager key does NOT verify, i.e. the
    first one encrypted under the negotiated session key.
    """
    ct = base64.b64decode(target["json"]["EncryptedMessage"])
    mac = base64.b64decode(target["json"]["HMAC"])
    for off in range(0, len(dump) - 32):
        window = dump[off:off + 32]
        if window.count(0) == 32:
            continue
        if hmac.new(window, ct, hashlib.sha256).digest() == mac:
            return window, off
    raise RuntimeError("session key not found in dump")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcap", default=EXTRACTED / "output.pcap", type=Path)
    ap.add_argument("--dump", default=EXTRACTED / "svchosts.DMP", type=Path)
    args = ap.parse_args()

    print(f"[*] pcap: {args.pcap}")
    msgs = tshark_messages(args.pcap)
    print(f"[*] C2 messages: {len(msgs)}  (first = checkin, carries RSA pubkey)")

    dump = args.dump.read_bytes()
    print(f"[*] dump: {args.dump} ({len(dump)//1024//1024} MB)")

    stager = find_static_key(dump, msgs)
    print(f"[+] stager key : {stager.hex()}")

    checkin = msgs[0]
    print(f"[+] checkin    : {decrypt(stager, checkin)[:60].decode(errors='replace')}...")

    first_session = next(m for m in msgs[1:] if not mac_ok(stager, m))
    print(f"[*] first session-key message: frame {first_session['frame']}")
    session, off = scan_for_session_key(dump, first_session)
    print(f"[+] session key: {session.hex()}  (dump offset 0x{off:x})")

    plain, flags = [], []
    for m in msgs:
        key = stager if mac_ok(stager, m) else session
        pt = decrypt(key, m)
        plain.append((m["frame"], m["json"]["Type"], pt))
        txt = pt.decode("latin1")
        for f in FLAG_RE.findall(txt):
            flags.append((m["frame"], f))
        # the operator sometimes returns the flag base64-encoded ("echo <b64>")
        for b64 in re.findall(r'"output":"([A-Za-z0-9+/=]{16,})"', txt):
            try:
                decoded = base64.b64decode(b64, validate=True).decode("latin1")
            except Exception:
                continue
            for f in FLAG_RE.findall(decoded):
                flags.append((m["frame"], f))

    # the base64-wrapped and plaintext tasks must agree
    uniq = sorted({f for _, f in flags if all(32 <= ord(c) < 127 for c in f)})
    print(f"[*] decrypted {len(plain)}/{len(msgs)} messages")
    for frame, f in flags:
        print(f"    frame {frame}: {f}")

    if not uniq:
        print("[-] no flag recovered")
        return 1
    if len(uniq) > 1:
        print(f"[!] inconsistent candidates: {uniq}")
        return 1

    # dump the exfiltrated screenshot if present (nice-to-have evidence)
    for frame, _type, pt in plain:
        if b"iVBORw0KGgo" in pt:
            try:
                raw = base64.b64decode(json.loads(pt)["output"])
                (EXTRACTED / "exfil_screenshot.png").write_bytes(raw)
                print(f"[+] exfiltrated PNG restored from frame {frame} ({len(raw)} bytes)")
            except Exception:
                pass

    print(f"[+] FLAG: {uniq[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
