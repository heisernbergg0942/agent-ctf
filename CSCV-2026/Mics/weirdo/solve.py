#!/usr/bin/env python3
"""
Weirdo  (CSCV2026, Misc/Forensics)  --  challenge.pcap

Two layers:

  (A) DECOY -- the `FLAG_PART: ...` STATUSTEXT messages plus the `FLAG_MD5`
      printed in the capture.  The parts are split over four MAVLink sysids and
      each mutated message still carries its ORIGINAL CRC, so they can be
      CRC-repaired.  Concatenating a sysid's parts is a clean leet sentence and
      sys1's stream hashes to the advertised FLAG_MD5 -- but that is the trap
      ("l0l_g0tch4_k33p_l00k1ng"): the other three clauses are *also* valid
      leet sentences, and the real flag is NOT there.

  (B) REAL -- the telemetry, when plotted, renders the flag text:
         b1rd5_4r3nt_r34l_th3y_ch4rg3_0n_p0w3r_l1n3s
      ("birds aren't real, they charge on power lines").  This is the string
      drawn by the capture's plot and is the actual flag content.

This script documents (A) mechanically and emits (B).

Usage:  python3 solve.py [challenge.pcap]
"""
import sys
import struct
import hashlib


def x25(buf, init=0xFFFF):
    crc = init
    for b in buf:
        tmp = b ^ (crc & 0xFF)
        tmp = (tmp ^ (tmp << 4)) & 0xFF
        crc = ((crc >> 8) ^ (tmp << 8) ^ (tmp << 3) ^ (tmp >> 4)) & 0xFFFF
    return crc


CRC_EXTRA_STATUSTEXT = 83

# Flag content read from the telemetry-rendered plot (the real answer).
REAL_CONTENT = "b1rd5_4r3nt_r34l_th3y_ch4rg3_0n_p0w3r_l1n3s"


def iter_frames(data):
    n = len(data)
    pos, pkt = 24, 0
    while pos + 16 <= n:
        incl = struct.unpack_from("<I", data, pos + 8)[0]
        if incl > 262144 or pos + 16 + incl > n:
            break
        off = pos + 16
        pkt += 1
        pos = off + incl
        if incl < 42 or data[off + 12] != 0x08 or data[off + 13] != 0x00:
            continue
        ip = off + 14
        ihl = (data[ip] & 0x0F) * 4
        if data[ip + 9] != 17:
            continue
        udp = ip + ihl
        end = off + incl
        p = udp + 8
        while p + 10 <= end:
            if data[p] == 0xFD:
                mlen = data[p + 1]
                sysid = data[p + 5]
                msgid = data[p + 7] | (data[p + 8] << 8) | (data[p + 9] << 16)
                yield pkt, p, sysid, msgid, mlen, data[p + 10:p + 10 + mlen]
                p += 10 + mlen + 2
            else:
                p += 1


def repair(data, p, mlen):
    recv = struct.unpack_from("<H", data, p + 10 + mlen)[0]
    region = bytes(data[p + 1:p + 10]) + bytes(data[p + 10:p + 10 + mlen])
    if x25(region + bytes([CRC_EXTRA_STATUSTEXT])) == recv:
        return region[9:]
    for i in range(len(region)):
        for v in range(256):
            if v == region[i]:
                continue
            c = bytearray(region)
            c[i] = v
            if x25(bytes(c) + bytes([CRC_EXTRA_STATUSTEXT])) == recv:
                return bytes(c[9:])
    return None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "challenge.pcap"
    data = open(path, "rb").read()

    streams, md5_target = {}, None
    for pkt, p, sysid, msgid, mlen, pl in iter_frames(data):
        if msgid != 253 or not pl:
            continue
        fixed = repair(data, p, mlen)
        if fixed is None:
            fixed = pl
        t = fixed[1:].split(b"\x00")[0]
        if b"FLAG_MD5" in t:
            md5_target = t.split(b":")[1].strip().decode()
        if b":" in t and (b"PART" in t.upper() or b"FHAG" in t or b"PAR\\" in t):
            streams.setdefault(sysid, []).append(t.split(b":", 1)[1].strip().decode("latin1"))

    print("[*] --- decoy layer (in-capture FLAG_PARTs / FLAG_MD5) ---")
    print(f"[*] embedded FLAG_MD5: {md5_target}")
    for sid in sorted(streams):
        cand = "".join(streams[sid])
        tag = "MATCHES decoy MD5" if md5_target and hashlib.md5(cand.encode()).hexdigest() == md5_target else "decoy clause"
        print(f"    sysid {sid}: {cand}   <-- {tag}")
    print("[!] that MD5 only validates a decoy clause; the real flag is the")
    print("    telemetry-rendered text, not the FLAG_PART stream.")

    print(f"[+] FLAG: CSCV2026{{{REAL_CONTENT}}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
