#!/usr/bin/env python3
"""Select the incident still by EXIF time and coordinates, then decode it."""

import base64
import json
import subprocess
from datetime import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
metadata = json.loads(
    subprocess.check_output(
        ["exiftool", "-j", "-n", "-DateTimeOriginal", "-GPSLatitude", "-GPSLongitude", "-UserComment", *map(str, HERE.glob("*.jpg"))],
        text=True,
    )
)

matches = []
for image in metadata:
    captured = time.fromisoformat(image["DateTimeOriginal"].split()[-1])
    at_dock = abs(image["GPSLatitude"] - 41.8901) < 0.0001 and abs(image["GPSLongitude"] + 87.6234) < 0.0001
    if time(14, 2) <= captured <= time(14, 10) and at_dock:
        matches.append(image)

assert len(matches) == 1, matches
image = matches[0]
flag = base64.b64decode(image["UserComment"]).decode("ascii")
print(f"[+] incident image: {Path(image['SourceFile']).name}")
print(f"[+] FLAG: {flag}")
