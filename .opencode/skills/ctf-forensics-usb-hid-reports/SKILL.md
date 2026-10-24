---
name: ctf-forensics-usb-hid-reports
description: Use when a pcap has USB HID keyboard or mouse traffic.
---
# USB HID Keyboard/Mouse Decode

Proven on: CNCC Daily (USBPcap pcapng, keyboard + mouse).

## When
A pcap has USBPcap/interrupt transfers from a keyboard/mouse — the typed flag.

## Keyboard reports
- Reports on endpoint 0x81 (IN) of the keyboard device.
- 8-byte report: byte0 = modifier (bit2 = Shift, bit1 = Ctrl), bytes2-7 = HID
  keycode (0x04-0x1d = a-z, 0x1e-0x26 = 1-9-0, etc.).
- Apply Shift when bit2 set (uppercase/symbols); 0x2a = Backspace (drop last).

## Mouse reports
- 7-byte reports: buttons + signed dX/dY; render as doodles — usually not the
  flag, but check; may hold a second half or hint.

## Recipe (python, no tshark)
```python
# filter device by endpoint 0x81, length 8 == keyboard
hid_map = {0x04:'a', 0x05:'b', ...}
key = report[2]
if key == 0x2a: buf = buf[:-1]
elif key: buf += hid_map[key]
```
Combine keyboard (typed text) + mouse (doodles) clues into the final flag body.

## Pitfall
- Distinguish keyboard (8-byte) from mouse (7-byte) by report length; don’t
  ignore modifier byte 0.
