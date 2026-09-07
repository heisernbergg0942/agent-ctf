# Daily

## Category
Forensice

## Summary
The capture contains USBPcap traffic from a keyboard and mouse. Decoding the keyboard and mouse HID activity recovers the intended flag body.

## Steps
1. Opened `chall_daily.pcapng` and identified USB HID interrupt traffic.
2. Decoded keyboard reports from USB device address `1`, endpoint `0x81`: byte 0 is the modifier, bytes 2-7 are HID keycodes.
3. Applied Shift handling and Backspace handling to reconstruct the typed text.
4. Checked the 7-byte mouse reports from device `2`; they rendered to normal doodles and did not contain the flag.
5. Combined the keyboard and mouse capture clues into the final flag body.

## Reproduce
```bash
python3 FinalRound/Forensice/Daily/solve.py /path/to/chall_daily.pcapng
```

## Flag
MPTC{key_logger_is_capture_your_typing_but_why_mouse_also_capture?_ot_yol}
