# A Quiet Home

## Category
Forensics (POCTF 2026 — Wave 4, FOR-137) — Home Assistant + Mosquitto MQTT + Z-Wave

## Summary
Elena's own device tracker puts her at Hollis all Thursday afternoon, yet her
Home Assistant history shows the front door unlocked via **keypad slot 04**
(the code she gave M. Halberd) at 14:47, motion in the study until 15:34, and
the door locked again from inside at 15:36. Thirty seconds after the unlock, a
Z-Wave node that is **not part of her installation** wakes up and publishes its
attributes over MQTT from `192.168.1.47` — a device no other frame in the
capture talks to, and the only device in the HA registry with **no entity**.
Its `product_serial` is the token: `UQNLGE2IWCBHCZ6P`.

Chain: **pcap MQTT PUBLISH (odd source) → HA devices row without an entity →
broker log client** — three independent corroborations of the same serial.

## Steps
1. Inventory the ZIP: `home-assistant_v2.db` (SQLite), `configuration.yaml`,
   `logs/mosquitto.log`, `pcaps/mqtt-capture.pcap` (12 packets).
2. `configuration.yaml` maps the lock keypad slots — **04 = "M.H." # committee
   member** — so the 14:47 unlock used Halberd's code, not Elena's.
3. Query the HA recorder for the intrusion window:
   ```
   1719942420  lock.front_door  unlocked  changed_by=keypad_04 code_slot=4
   1719942450  zwave.rf_key_c4pf5  on     <-- 30 s later
   1719943320  zwave.rf_key_c4pf5  off
   1719945120  zwave.rf_key_c4pf5  on     <-- study motion window
   1719945360  lock.front_door  locked   keypad_04
   ```
   `device_tracker.elena_iphone` is `not_home` for the whole window.
4. Read the pcap. Every PUBLISH comes from `192.168.1.11` (the Zigbee/Z-Wave
   bridge) **except frame 6**:
   ```
   192.168.1.47 -> 192.168.1.10  topic zwave/rf_key_c4pf5/attributes
   {"node_id": 47, "product_id": "0x0037", "product_type": "0x0217",
    "product_serial": "UQNLGE2IWCBHCZ6P",
    "manufacturer": "Aeotec", "model": "MiniMote Key Fob (ZW088)"}
   ```
5. Corroborate in `devices`: 15 devices, 14 entities — the orphan is
   `"RF Key Fob (unknown pairing)"`, identifiers `[["zwave",
   "UQNLGE2IWCBHCZ6P"]]`, i.e. paired at the radio level but never integrated.
6. Corroborate in `mosquitto.log`: `New client connected from 192.168.1.47 as
   zwave_c4pf5`, one 256-byte PUBLISH on `zwave/rf_key_c4pf5/attributes`, then
   `Client zwave_c4pf5 disconnected` — a guest radio inside the apartment.

## Reproduce
```bash
cd POCTF/Forensics/For4
python3 solve.py marchetti-2026-14-elena-ha-team-1486.zip
```
Single-source check (pcap only):
```bash
tshark -r elena-ha-backup/pcaps/mqtt-capture.pcap -x -Y "frame.number==6"
```
Artifact SHA-256:
`1e0ca6a9ad0a9a1fd045f4f0870e0150e2d555f631e8e3a5698c2cd4dae6970d`

## Flag
Raw token: `UQNLGE2IWCBHCZ6P` (16 chars, A–Z/2–7; submit raw or wrapped)

Index form: `POCTF{UQNLGE2IWCBHCZ6P}`

Verified locally: a fresh `solve.py` rerun extracts the same serial from the
pcap and confirms it independently against the HA device registry (orphan
device) and the broker log (client `zwave_c4pf5` from `192.168.1.47`).

## Details preserved for later waves
| Item | Value |
|---|---|
| Intruder IP / MQTT client | `192.168.1.47` / `zwave_c4pf5` |
| Device | Aeotec **MiniMote Key Fob (ZW088)**, Z-Wave node 47, product `0x0037`/`0x0217` |
| Serial | `UQNLGE2IWCBHCZ6P` (only registry device with no entity) |
| Entry method | keypad slot 04 = "M.H." (M. Halberd, committee member) — same 04 used to re-lock |
| Guardrail | Elena's iPhone `not_home` (Hollis GPS) for the entire 14:47–15:36 window |
| Occupancy | study motion 14:47→15:34; fob on 14:47:30, off 15:02, on 15:32 |
| Implication | the key fob was **carried in** and woke only inside — it is the object, and its owner used Halberd's code |
| Cross-wave | Halberd is the "approver of record" from Wave 3 and the 1974-monograph author from Wave 2; the Committee thread continues |
