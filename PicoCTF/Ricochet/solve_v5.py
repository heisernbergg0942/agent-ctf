#!/usr/bin/env python3
"""Ricochet exploit - working with controller at 0x99, minimal rx interference."""
import requests, json, time, monocypher, os, sys

SERVER = "http://activist-birds.picoctf.net:54904"
ROBOT, CTRL_ORIG, CTRL_NOW = 0x20, 0x10, 0x99

def rx(): return requests.get(SERVER+"/radio_rx").json()
def tx(m): requests.post(SERVER+"/radio_tx", json=m)
def st(): return requests.get(SERVER+"/state").json()

our_priv = os.urandom(32)
our_pub = monocypher.compute_key_exchange_public_key(our_priv)
our_shared = None

def decrypt(e, sk):
    k = monocypher.blake2b(sk)[:32]
    c, t, n = e.split(";")
    return monocypher.unlock(k, bytes.fromhex(n), bytes.fromhex(t), bytes.fromhex(c))

def encrypt(p, sk):
    k = monocypher.blake2b(sk)[:32]
    n = os.urandom(24)
    t, c = monocypher.lock(k, n, p.encode())
    return c.hex()+";"+t.hex()+";"+n.hex()

# Step 1: Oracle at 0x99
print("[1] Oracle...")
rx()
oracle = {}
for msg in ["south","east","north","west","","get_movement"]:
    rx()
    tx({"msg_type":"validate","src":0xFF,"dst":CTRL_NOW,"challenge":msg})
    time.sleep(0.15)
    for m in rx():
        if m.get('msg_type')=='ack_validate' and m.get('dst')==0xFF:
            oracle[msg] = m['response']
            print(f"  {repr(msg)}: {m['response'][:35]}...")
            break
print(f"  {len(oracle)}/6 collected")

# Step 2: Start robot
print("[2] Starting robot...")
rx()
requests.get(SERVER+"/start")
time.sleep(0.5)

# Step 3: Relay validate from robot->0x10 to controller->0x99
msgs = rx()
v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL_ORIG]
if not v:
    # Keep trying
    for _ in range(10):
        time.sleep(0.3)
        msgs = rx()
        v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL_ORIG]
        if v: break
    else:
        print("[!] No validate from robot")
        for m in msgs: print(f"  {m.get('msg_type')} src=0x{m.get('src'):02x} dst=0x{m.get('dst'):02x}")
        sys.exit(1)

print(f"  Robot challenge: {v[0]['challenge'][:20]}...")
tx({"msg_type":"validate","src":ROBOT,"dst":CTRL_NOW,"challenge":v[0]['challenge']})

# Step 4: Wait for key_exchange, inject our key
print("[4] Waiting for key_exchange...")
time.sleep(0.5)
msgs = rx()
keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']
if not keyx:
    for _ in range(10):
        time.sleep(0.3)
        msgs = rx()
        keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']
        if keyx: break
    else:
        print("[!] No key_exchange")
        for m in msgs: print(f"  {m.get('msg_type')} src=0x{m.get('src'):02x} dst=0x{m.get('dst'):02x}")
        sys.exit(1)

robot_pub = bytes.fromhex(keyx[0]['key'])
print(f"  Robot pub: {robot_pub.hex()[:30]}...")

# Don't forward to controller - inject OUR key only
tx({"msg_type":"ack_key_exchange","src":CTRL_ORIG,"dst":ROBOT,"key":our_pub.hex()})
our_shared = monocypher.key_exchange(our_priv, robot_pub)
print(f"  Shared: {our_shared.hex()[:30]}...")

# Step 5: Secure channel - send bad ack immediately, then inject command
print("[5] Secure channel...")
# Pre-send a bad ack - if robot is already waiting, it'll get it
bad_ack = json.dumps({"message":"","nonce":0,"hmac":"0"*128})
tx({"msg_type":"secure_data_ack","src":CTRL_ORIG,"dst":ROBOT,"encrypted":encrypt(bad_ack, our_shared)})
print("  Pre-sent bad ack")

# Now wait for secure_data to confirm, then wait for secure_data_request
for attempt in range(40):
    time.sleep(0.25)
    msgs = rx()
    sd = [m for m in msgs if m.get('msg_type')=='secure_data' and m.get('dst')==CTRL_ORIG]
    sdq = [m for m in msgs if m.get('msg_type')=='secure_data_request' and m.get('dst')==CTRL_ORIG]

    if sd:
        plain = decrypt(sd[0]['encrypted'], our_shared)
        if plain is None:
            print("[!] DECRYPT FAILED - wrong DH key!")
            sys.exit(1)
        inner = json.loads(plain)
        print(f"  Robot secure_data: {inner['message']} nonce={inner['nonce']}")
        keys_ok = inner['hmac'] == oracle.get('get_movement','')
        print(f"  HMAC keys match: {keys_ok}")

        # Re-send bad ack
        tx({"msg_type":"secure_data_ack","src":CTRL_ORIG,"dst":ROBOT,"encrypted":encrypt(bad_ack, our_shared)})
        print("  Re-sent bad ack")

    if sdq:
        print(f"  Robot sent secure_data_request!")
        # Send custom command at nonce=0
        cmd = "south"
        if cmd in oracle:
            payload = json.dumps({"message":cmd,"nonce":0,"hmac":oracle[cmd]})
            tx({"msg_type":"secure_data_response","src":CTRL_ORIG,"dst":ROBOT,
                "encrypted":encrypt(payload, our_shared)})
            print(f"  INJECTED '{cmd}'!")
        else:
            print(f"  [!] No oracle for '{cmd}'")
        break

else:
    print("[!] No secure messages from robot")
    # Check state
    s = st()
    print(f"  State: pos={s['pos']}, running={s['running']}")
    print(f"  Log: {s['log'][-3:]}")

# Step 6: Check result
time.sleep(3)
s = st()
print(f"\n[6] Result: pos={s['pos']}, flag='{s['flag']}', running={s['running']}")
