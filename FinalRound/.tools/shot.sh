#!/usr/bin/env bash
# shot.sh — headless screenshot for CTF writeups
# Usage: shot.sh <url> <output.png> [width] [height]
#   Full-page PNG via headless Chromium. No X display needed.
# Examples:
#   shot.sh "https://target/login" login.png
#   shot.sh "https://target/?p=home.php" home.png 1440 1000
set -euo pipefail
URL="${1:?usage: shot.sh <url> <output.png> [w] [h]}"
OUT="${2:?usage: shot.sh <url> <output.png> [w] [h]}"
W="${3:-1280}"; H="${4:-900}"
BROWSER="$(command -v chromium || command -v google-chrome || command -v chromium-browser)"
"$BROWSER" --headless --no-sandbox --disable-gpu --hide-scrollbars \
  --ignore-certificate-errors --run-all-compositor-stages-before-draw \
  --virtual-time-budget=4000 --window-size="${W},${H}" \
  --screenshot="$OUT" "$URL" 2>/dev/null
echo "[+] saved $OUT ($(file -b "$OUT"))"
