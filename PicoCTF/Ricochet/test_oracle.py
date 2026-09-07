#!/usr/bin/env python3
"""Quick test: query validate oracle and start building the MITM exploit."""

import requests, json, time, monocypher, os, sys

SERVER = "http://activist-birds.picoctf.net:59991"
def rx(): return requests.get(SERVER+"/radio_rx").json()
def tx(m): requests.post(SERVER+"/radio_tx", json=m)

# ── Query validate oracle for various messages ──
print("[*] Querying validate oracle for HMACs at nonce=0...")

for msg in ["", "get_movement", "south", "east", "north", "west"]:
    rx()  # clear
    tx({"msg_type":"validate","src":0xFF,"dst":0x10,"challenge":msg})
    time.sleep(0.2)
    msgs = rx()
    for m in msgs:
        if m.get('msg_type') == 'ack_validate' and m.get('dst') == 0xFF:
            print(f"  HMAC('{msg}', 0) = {m['response'][:40]}...")
            break
    else:
        print(f"  HMAC('{msg}', 0) = [no response]")

# ── Check current robot state ──
s = requests.get(SERVER+"/state").json()
print(f"\n[*] Robot pos: {s['pos']}, running: {s['running']}")
print(f"[*] Map:")
for r, row in enumerate(s['map']):
    line = ""
    for c, v in enumerate(row):
        if [r,c] == s['pos']: line += "R"
        elif v == 2: line += "F"
        elif v == 1: line += "#"
        else: line += "."
    print(f"  {line}")
