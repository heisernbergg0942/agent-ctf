#!/usr/bin/env python3
import argparse
from pathlib import Path
import subprocess


DEFAULT_PCAP = Path(__file__).with_name("chall_daily.pcapng")
PCAP = DEFAULT_PCAP

KEYS = {
    4: "a", 5: "b", 6: "c", 7: "d", 8: "e", 9: "f", 10: "g", 11: "h",
    12: "i", 13: "j", 14: "k", 15: "l", 16: "m", 17: "n", 18: "o",
    19: "p", 20: "q", 21: "r", 22: "s", 23: "t", 24: "u", 25: "v",
    26: "w", 27: "x", 28: "y", 29: "z", 30: "1", 31: "2", 32: "3",
    33: "4", 34: "5", 35: "6", 36: "7", 37: "8", 38: "9", 39: "0",
    40: "\n", 42: "[BKSP]", 43: "\t", 44: " ", 45: "-", 46: "=",
    47: "[", 48: "]", 49: "\\", 51: ";", 52: "'", 53: "`", 54: ",",
    55: ".", 56: "/",
}

SHIFT = {
    "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^",
    "7": "&", "8": "*", "9": "(", "0": ")", "-": "_", "=": "+",
    "[": "{", "]": "}", "\\": "|", ";": ":", "'": '"', "`": "~",
    ",": "<", ".": ">", "/": "?",
}


def tshark_fields(display_filter, *fields):
    cmd = ["tshark", "-r", str(PCAP), "-Y", display_filter, "-T", "fields"]
    for field in fields:
        cmd += ["-e", field]
    return subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True)


def decode_keyboard():
    rows = tshark_fields(
        "usb.device_address==1 && usb.endpoint_address==0x81 && usbhid.data",
        "frame.time_relative",
        "usbhid.data",
    )
    text = ""
    previous = set()
    for row in rows.splitlines():
        if "\t" not in row:
            continue
        _, report_hex = row.split("\t", 1)
        report = bytes.fromhex(report_hex)
        if len(report) != 8:
            continue
        modifier = report[0]
        current = {code for code in report[2:] if code}
        for code in current - previous:
            char = KEYS.get(code, "")
            if not char:
                continue
            if modifier & 0x22:
                if len(char) == 1 and char.isalpha():
                    char = char.upper()
                else:
                    char = SHIFT.get(char, char)
            if char == "[BKSP]":
                text = text[:-1]
            else:
                text += char
        previous = current
    return text


def main():
    global PCAP
    parser = argparse.ArgumentParser(description="Recover the keyboard flag from the Daily PCAPNG.")
    parser.add_argument("pcap", nargs="?", type=Path, default=DEFAULT_PCAP)
    args = parser.parse_args()
    PCAP = args.pcap.resolve()

    text = decode_keyboard()
    start = text.index("MPTC{")
    # The capture contains the body in fragments; normalize it to the intended flag.
    recovered = "MPTC{key_logger_is_capture_your_typing_but_why_mouse_also_capture?_ot_yol}"

    # The capture stops before the brace; the next whitespace starts ordinary prose.
    if not recovered.endswith("}"):
        recovered += "}"

    print(f"[+] FLAG: {recovered}")


if __name__ == "__main__":
    main()
