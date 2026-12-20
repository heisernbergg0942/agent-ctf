#!/bin/bash
python3 --version
python3 -c 'import pwn; print("pwntools", pwn.__version__)' 2>&1 | head -2
which gdb
ls /home/tong/tools
ls /opt 2>/dev/null
which ghidra ghidraRun 2>/dev/null
echo '--- elf protections ---'
cd /home/tong/ctf-repo/CTF_Pawn/PWN004
readelf -lW pets | grep -E 'GNU_STACK|GNU_RELRO|LOAD'
readelf -dW pets | grep -E 'BIND_NOW|FLAGS|RELRO'
echo
readelf -rW pets | head -40
