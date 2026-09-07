#!/usr/bin/env python3
"""Ricochet exploit - fixed timing, minimal rx() calls."""
import requests, json, time, monocypher, os, sys

SERVER = "http://activist-birds.picoctf.net:54904"
ROBOT, CTRL = 0x20, 0x10

def rx(): return requests.get(SERVER+"/radio_rx").json()
def tx(m): requests.post(SERVER+"/radio_tx", json=m)

our_priv = os.urandom(32)
our_pub = monocypher.compute_key_exchange_public_key(our_priv)
our_shared = None

def decrypt(enc_str, sk):
    k = monocypher.blake2b(sk)[:32]
    ct, tag, nonce = enc_str.split(";")
    return monocypher.unlock(k, bytes.fromhex(nonce), bytes.fromhex(tag), bytes.fromhex(ct))

def encrypt(pt, sk):
    k = monocypher.blake2b(sk)[:32]
    nonce = os.urandom(24)
    tag, ct = monocypher.lock(k, nonce, pt.encode())
    return ct.hex() + ";" + tag.hex() + ";" + nonce.hex()

# ── Step 1: HMAC oracle ──
print("[1] Oracle...")
rx()
oracle = {}
for msg in ["south","east","north","west","","get_movement"]:
    tx({"msg_type":"validate","src":0xFF,"dst":CTRL,"challenge":msg})
    time.sleep(0.1)
for m in rx():
    if m.get('msg_type')=='ack_validate':
        # Need to identify which challenge -> response
        pass
# Better: query one at a time
oracle = {}
for msg in ["south","east","north","west","","get_movement"]:
    rx()
    tx({"msg_type":"validate","src":0xFF,"dst":CTRL,"challenge":msg})
    time.sleep(0.15)
    for m in rx():
        if m.get('msg_type')=='ack_validate' and m.get('dst')==0xFF:
            oracle[msg] = m['response']
            print(f"  {msg}: {m['response'][:30]}...")
            break
print(f"  {len(oracle)} HMACs collected")

# ── Step 2: Move controller ──
print("[2] Move controller...")
rx()
tx({"msg_type":"set_addr","src":0xFF,"dst":CTRL,"new_addr":0x99})
time.sleep(0.1)

# ── Step 3: Start robot, relay validate ──
print("[3] Start robot...")
rx()
requests.get(SERVER+"/start")
time.sleep(0.3)

msgs = rx()
v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL]
if v:
    challenge = v[0]['challenge']
    print(f"  Challenge: {challenge[:20]}...")
    tx({"msg_type":"validate","src":ROBOT,"dst":0x99,"challenge":challenge})
else:
    print("[!] No validate")
    sys.exit(1)

# Wait for robot to get ack_validate and send key_exchange
# DON'T poll too much - let robot process
time.sleep(0.5)
msgs = rx()
keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']
print(f"  key_exchange seen: {bool(keyx)}")
for m in msgs: print(f"    {m.get('msg_type')} src=0x{m.get('src'):02x} dst=0x{m.get('dst'):02x}")

if not keyx:
    print("[!] No key_exchange")
    sys.exit(1)

# ── Step 4: MITM DH ──
print("[4] MITM DH...")
robot_pub = bytes.fromhex(keyx[0]['key'])
# Inject OUR key, don't forward to controller
tx({"msg_type":"ack_key_exchange","src":CTRL,"dst":ROBOT,"key":our_pub.hex()})
our_shared = monocypher.key_exchange(our_priv, robot_pub)
print(f"  Shared: {our_shared.hex()[:30]}...")

# ── Step 5: Wait for secure_data ──
print("[5] Waiting for secure_data...")
# Wait longer, poll less frequently
for attempt in range(30):
    time.sleep(0.5)
    msgs = rx()
    sd = [m for m in msgs if m.get('msg_type')=='secure_data' and m.get('dst')==CTRL]
    if sd:
        print(f"  Got secure_data!")
        # Decrypt and check
        plain = decrypt(sd[0]['encrypted'], our_shared)
        if plain is None:
            print("[!] Decrypt FAILED - DH keys don't match!")
            print(f"  encrypted: {sd[0]['encrypted'][:60]}")
            sys.exit(1)
        inner = json.loads(plain)
        print(f"  Inner: msg='{inner['message']}' nonce={inner['nonce']}")
        print(f"  HMAC match: {inner['hmac'] == oracle.get('get_movement')}")

        # Send bad ack - robot falls through to recv_secure_data (nonce stays 0)
        bad = json.dumps({"message":"","nonce":0,"hmac":"0"*128})
        tx({"msg_type":"secure_data_ack","src":CTRL,"dst":ROBOT,"encrypted":encrypt(bad, our_shared)})
        print("  Sent bad ack")
        break

    # Also check for debug messages indicating failure
    for m in msgs:
        if m.get('msg_type') == 'debug':
            print(f"  DEBUG: {m.get('message','')[:80]}")

    if attempt == 5:
        print(f"  Still waiting... (attempt {attempt})")
else:
    print("[!] No secure_data from robot")
    sys.exit(1)

# ── Step 6: Inject custom movement ──
print("[6] Injecting custom movement...")
time.sleep(0.8)  # Wait for robot's recv_secure_data to send secure_data_request

# Robot should now be in recv_secure_data with nonce=0
# Send our custom command
cmd = "south"
if cmd not in oracle:
    print(f"[!] No oracle for {cmd}")
    sys.exit(1)

inner = json.dumps({"message":cmd,"nonce":0,"hmac":oracle[cmd]})
tx({"msg_type":"secure_data_response","src":CTRL,"dst":ROBOT,"encrypted":encrypt(inner, our_shared)})
print(f"  Sent '{cmd}'")

time.sleep(4)
s = requests.get(SERVER+"/state").json()
print(f"\n[7] RESULT: pos={s['pos']}, flag={s['flag']}, running={s['running']}")
print(f"  Log: {s['log'][-3:]}")
