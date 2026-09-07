#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
gcc -O2 -o human_firewall main.c
strip --strip-all human_firewall
mv human_firewall ../dist/human_firewall
echo "[+] built dist/human_firewall"
file ../dist/human_firewall
