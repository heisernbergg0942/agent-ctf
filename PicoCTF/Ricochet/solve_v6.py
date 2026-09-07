#!/usr/bin/env python3
"""Ricochet - complete exploit, single shot, fresh instance."""
import requests, json, time, monocypher, os, sys

S = "http://activist-birds.picoctf.net:54904"
ROBOT, CTRL = 0x20, 0x10

def rx(): return requests.get(S+"/radio_rx").json()
def tx(m): requests.post(S+"/radio_tx", json=m)

our_priv = os.urandom(32)
our_pub = monocypher.compute_key_exchange_public_key(our_priv)
our_shared = None

def dec(e, sk):
    k = monocypher.blake2b(sk)[:32]
    c, t, n = e.split(";")
    return monocypher.unlock(k, bytes.fromhex(n), bytes.fromhex(t), bytes.fromhex(c))

def enc(p, sk):
    k = monocypher.blake2b(sk)[:32]
    n = os.urandom(24)
    t, c = monocypher.lock(k, n, p.encode())
    return c.hex()+";"+t.hex()+";"+n.hex()

print("=== RICOCHET EXPLOIT ===")

# ── Step 1: HMAC Oracle ──
print("[1] HMAC Oracle...")
rx()
oracle = {}
for msg in ["south","east","north","west","","get_movement"]:
    rx()
    tx({"msg_type":"validate","src":0xFF,"dst":CTRL,"challenge":msg})
    time.sleep(0.15)
    for m in rx():
        if m.get('msg_type')=='ack_validate' and m.get('dst')==0xFF:
            oracle[msg] = m['response']
            print(f"  {msg}: {m['response'][:35]}...")
            break
assert len(oracle)==6, f"Only got {len(oracle)} oracle values"

# ── Step 2: Move controller ──
print("[2] Move controller to 0x99...")
rx()
tx({"msg_type":"set_addr","src":0xFF,"dst":CTRL,"new_addr":0x99})
time.sleep(0.1)

# ── Step 3: Start robot + relay validate ──
print("[3] Start robot & relay...")
rx()
requests.get(S+"/start")
time.sleep(0.4)

# Get validate, forward to controller at 0x99
msgs = rx()
v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL]
for _ in range(15):
    if v: break
    time.sleep(0.2)
    msgs = rx()
    v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL]

if not v:
    print("[!] No validate - robot stuck"); sys.exit(1)

print(f"  Challenge: {v[0]['challenge'][:20]}...")
tx({"msg_type":"validate","src":ROBOT,"dst":0x99,"challenge":v[0]['challenge']})
time.sleep(0.3)

# ── Step 4: MITM DH ──
print("[4] MITM key exchange...")
msgs = rx()
keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']
for _ in range(15):
    if keyx: break
    time.sleep(0.2)
    msgs = rx()
    keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']

if not keyx:
    print("[!] No key_exchange"); sys.exit(1)

robot_pub = bytes.fromhex(keyx[0]['key'])
print(f"  Robot DH pub: {robot_pub.hex()[:30]}...")

# Inject our key - do NOT forward to controller
tx({"msg_type":"ack_key_exchange","src":CTRL,"dst":ROBOT,"key":our_pub.hex()})
our_shared = monocypher.key_exchange(our_priv, robot_pub)
print(f"  Our shared: {our_shared.hex()[:30]}...")

# ── Step 5: Secure channel ──
print("[5] Secure channel...")

# Wait for secure_data
sd = None
bad_ack = json.dumps({"message":"","nonce":0,"hmac":"0"*128})
bad_enc = enc(bad_ack, our_shared)

for attempt in range(50):
    time.sleep(0.2)
    msgs = rx()
    sd = [m for m in msgs if m.get('msg_type')=='secure_data' and m.get('dst')==CTRL]
    sdq = [m for m in msgs if m.get('msg_type')=='secure_data_request' and m.get('dst')==CTRL]

    if sd:
        plain = dec(sd[0]['encrypted'], our_shared)
        if plain is None:
            print("[!] DECRYPT FAILED - DH key mismatch!")
            sys.exit(1)

        inner = json.loads(plain)
        print(f"  Robot: '{inner['message']}' nonce={inner['nonce']}")
        print(f"  HMAC match: {inner['hmac'] == oracle.get('get_movement')}")

        # Send bad ack -> robot falls through to recv_secure_data
        tx({"msg_type":"secure_data_ack","src":CTRL,"dst":ROBOT,"encrypted":bad_enc})
        print("  Sent bad ack")
        # Continue polling for secure_data_request
        continue

    if sdq:
        print(f"  Robot sent secure_data_request!")

        # Send custom movement at nonce=0 using oracle HMAC
        cmd = "east"  # First movement
        if cmd not in oracle:
            print(f"[!] No oracle for '{cmd}'")
            sys.exit(1)

        payload = json.dumps({"message":cmd,"nonce":0,"hmac":oracle[cmd]})
        tx({"msg_type":"secure_data_response","src":CTRL,"dst":ROBOT,
            "encrypted":enc(payload, our_shared)})
        print(f"  >>> INJECTED '{cmd}'!")
        break

    # Debug check
    for m in msgs:
        if m.get('msg_type') == 'debug':
            print(f"  [DEBUG] {m.get('message','')[:100]}")

else:
    print("[!] Timeout waiting for secure messages")
    # Check state
    s = requests.get(S+"/state").json()
    print(f"  pos={s['pos']}, running={s['running']}")
    sys.exit(1)

# ── Step 6: Wait for movement ──
print("[6] Waiting for robot movement...")
time.sleep(3)
s = requests.get(S+"/state").json()
print(f"\n  Position: {s['pos']}")
print(f"  Flag: {s['flag']}")
print(f"  Running: {s['running']}")
print(f"  Log: {s['log'][-3:]}")
