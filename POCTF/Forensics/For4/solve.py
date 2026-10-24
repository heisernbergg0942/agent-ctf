#!/usr/bin/env python3
"""
POCTF 2026 Wave 4 - "A Quiet Home" (Forensics, HA/MQTT/Z-Wave)

Chain: find the Z-Wave device that appeared only during the intrusion window,
then recover its 16-char base32 product serial.

Three corroborating sources in marchetti-2026-14-elena-ha-team-*.zip:
  1. pcaps/mqtt-capture.pcap  - MQTT PUBLISH from 192.168.1.47 (every other
     frame is from the HA bridge .11) on topic zwave/rf_key_c4pf5/attributes;
     JSON payload carries product_serial.
  2. home-assistant_v2.db     - devices table: "RF Key Fob (unknown pairing)"
     (Aeotec MiniMote ZW088) is the only device with NO entry in entities.
  3. logs/mosquitto.log       - client zwave_c4pf5 from 192.168.1.47 connects
     30 s after the keypad_04 unlock, disconnects before the re-lock.

Timeline (db states):
  1719942420  lock.front_door  UNLOCKED  changed_by=keypad_04 code_slot=4 (M.H.)
  1719942450  zwave.rf_key_c4pf5 ON     (intruder's key fob inside)
  1719943320  zwave.rf_key_c4pf5 OFF
  1719945120  zwave.rf_key_c4pf5 ON     (study motion window)
  1719945360  lock.front_door  LOCKED   keypad_04 again

Usage: python3 solve.py marchetti-2026-14-elena-ha-team-1486.zip
"""
import argparse
import json
import os
import re
import sqlite3
import struct
import sys
import tempfile
import zipfile

B32 = re.compile(r"\b[A-Z2-7]{16}\b")


def parse_pcap_mqtt(path):
    """Yield (src_ip, topic, payload) for MQTT PUBLISH packets in a pcap."""
    d = open(path, "rb").read()
    assert d[:4] == b"\xd4\xc3\xb2\xa1", "not a little-endian pcap"
    snap, linktype = struct.unpack("<II", d[16:24])
    off, pkts = 24, []
    while off + 16 <= len(d):
        _ts, _tu, incl, orig = struct.unpack("<IIII", d[off:off + 16])
        pkts.append(d[off + 16: off + 16 + incl])
        off += 16 + incl

    for pkt in pkts:
        if linktype != 1:
            continue
        if len(pkt) < 54 or pkt[12:14] != b"\x08\x00":
            continue
        ihl = (pkt[14] & 0x0F) * 4
        src = ".".join(str(b) for b in pkt[26:30])
        tcp = pkt[14 + ihl:]
        if len(tcp) < 20 or tcp[2:4] != b"\x07\x5b":  # dst port 1883
            continue
        doff = (tcp[12] >> 4) * 4
        payload = tcp[doff:]
        if not payload or payload[0] >> 4 != 3:  # MQTT PUBLISH
            continue
        # remaining length varint
        rl, mult, i = 0, 1, 1
        while True:
            b = payload[i]
            rl += (b & 0x7F) * mult
            i += 1
            mult *= 128
            if not b & 0x80:
                break
        tlen = struct.unpack(">H", payload[i:i + 2])[0]
        topic = payload[i + 2: i + 2 + tlen].decode()
        body = payload[i + 2 + tlen: i + rl if rl <= len(payload) else None]
        yield src, topic, body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("artifact", help="zip or extracted elena-ha-backup dir")
    args = ap.parse_args()

    root = args.artifact
    tmp = None
    if os.path.isfile(args.artifact) and zipfile.is_zipfile(args.artifact):
        tmp = tempfile.mkdtemp(prefix="ha_")
        zipfile.ZipFile(args.artifact).extractall(tmp)
        root = tmp

    def locate(name, base):
        for dirpath, _d, files in os.walk(base):
            if name in files:
                return os.path.join(dirpath, name)
        return os.path.join(base, name)

    pcap = locate("mqtt-capture.pcap", root)
    db = locate("home-assistant_v2.db", root)
    log = locate("mosquitto.log", root)

    print(f"[*] pcap: {pcap}")
    serials = {}
    for src, topic, body in parse_pcap_mqtt(pcap):
        print(f"    {src:>14}  {topic}")
        try:
            j = json.loads(body.decode("utf-8", "replace"))
        except Exception:
            continue
        if "product_serial" in j:
            serials[j["product_serial"]] = (src, topic, j)

    # corroborate with the HA db: device with serial but no entity
    if os.path.exists(db):
        con = sqlite3.connect(db)
        devs = con.execute("select id, name, manufacturer, model, identifiers "
                           "from devices").fetchall()
        ents = con.execute("select device_id, unique_id from entities").fetchall()
        known = set()
        for _id, name, man, model, ident in devs:
            for s in B32.findall(ident or ""):
                known.add(s)
        # entities.unique_id is "<serial>-01" style; an orphan device has a
        # serial no entity unique_id starts with
        orphan = set()
        for _id, name, man, model, ident in devs:
            for s in B32.findall(ident or ""):
                if not any((u or "").startswith(s) for (_d, u) in ents):
                    orphan.add((s, name))
        con.close()
        print(f"[*] devices with serials: {len(known)}; "
              f"devices WITHOUT an entity: {[o[1] for o in orphan]}")
        for s, name in orphan:
            serials.setdefault(s, (db, "devices.identifiers", {"name": name}))

    # corroborate with the broker log
    if os.path.exists(log):
        txt = open(log, encoding="utf-8", errors="replace").read()
        for line in txt.splitlines():
            if "rf_key" in line or "192.168.1.47" in line:
                print(f"    [log] {line}")

    if not serials:
        print("[-] no product_serial found")
        return 1

    for s, (src, where, j) in serials.items():
        print(f"[+] serial {s}  (via {where}, src={src})")
        print(f"    device: {j.get('manufacturer')} {j.get('model')} "
              f"node_id={j.get('node_id')}")
    token = list(serials)[0]
    if len(serials) == 1 and re.fullmatch(r"[A-Z2-7]{16}", token):
        print(f"[+] TOKEN: {token}")
        return 0
    print(f"[+] best candidate TOKEN: {token}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
