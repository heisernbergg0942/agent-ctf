#!/usr/bin/env python3
"""Decode the four-character answer hidden by the continuity panel lamp test."""

import argparse
import json
import urllib.parse
import urllib.request


MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z", "-----": "0", ".----": "1", "..---": "2",
    "...--": "3", "....-": "4", ".....": "5", "-....": "6",
    "--...": "7", "---..": "8", "----.": "9",
}


def fetch_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "continuity-auditor/1.0"})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def clock_url(panel_url):
    parsed = urllib.parse.urlparse(panel_url)
    query = urllib.parse.parse_qs(parsed.query)
    required = ("api", "game", "team")
    missing = [name for name in required if not query.get(name)]
    if missing:
        raise ValueError("panel URL is missing: " + ", ".join(missing))

    params = {name: query[name][0] for name in ("game", "team")}
    if query.get("t"):
        params["t"] = query["t"][0]
    return query["api"][0].rstrip("/") + "/clock?" + urllib.parse.urlencode(params)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("panel_url", help="full continuity-panel URL")
    args = parser.parse_args()

    state = fetch_json(clock_url(args.panel_url))
    marks = state.get("marks")
    if not isinstance(marks, list) or len(marks) != 4:
        raise RuntimeError(f"expected four mark frames, received {marks!r}")

    try:
        answer = "".join(MORSE[mark] for mark in marks)
    except KeyError as error:
        raise RuntimeError(f"unknown Morse frame: {error.args[0]!r}") from error

    print("[*] marks:", " ".join(marks))
    print(f"[+] ANSWER: {answer}")


if __name__ == "__main__":
    main()
