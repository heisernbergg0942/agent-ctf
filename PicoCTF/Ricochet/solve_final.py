#!/usr/bin/env python3
"""Ricochet complete exploit - fresh instance."""
import requests, json, time, monocypher, os, sys

SERVER = sys.argv[1] if len(sys.argv) > 1 else "http://activist-birds.picoctf.net:54904"
ROBOT, CTRL = 0x20, 0x10

def rx(): return requests.get(SERVER+"/radio_rx").json()
def tx(m): requests.post(SERVER+"/radio_tx", json=m)
def st(): return requests.get(SERVER+"/state").json()

our_priv = os.urandom(32)
our_pub = monocypher.compute_key_exchange_public_key(our_priv)
our_shared = None

def compute_hmac(msg, nonce, key):
    h = (msg + str(nonce) + key.hex()).encode()
    for _ in range(32): h = monocypher.blake2b(h + key)
    return monocypher.blake2b(h)

def decrypt(enc_str, sk):
    k = monocypher.blake2b(sk)[:32]
    ct, tag, nonce = enc_str.split(";")
    return monocypher.unlock(k, bytes.fromhex(nonce), bytes.fromhex(tag), bytes.fromhex(ct))

def encrypt(pt, sk):
    k = monocypher.blake2b(sk)[:32]
    nonce = os.urandom(24)
    tag, ct = monocypher.lock(k, nonce, pt.encode())
    return ct.hex() + ";" + tag.hex() + ";" + nonce.hex()

# ── Step 1: Get HMAC oracle values ──
print("="*60)
print("[1] Querying HMAC oracle...")
rx()
oracle = {}
for msg in ["south", "east", "north", "west", "", "get_movement"]:
    tx({"msg_type":"validate","src":0xFF,"dst":CTRL,"challenge":msg})
    time.sleep(0.12)
    for m in rx():
        if m.get('msg_type')=='ack_validate' and m.get('dst')==0xFF:
            oracle[msg] = m['response']
            break
print(f"  Got {len(oracle)} HMACs: {list(oracle.keys())}")

# ── Step 2: Move controller to 0x99 ──
print("\n[2] Moving controller to 0x99...")
rx()
tx({"msg_type":"set_addr","src":0xFF,"dst":CTRL,"new_addr":0x99})
time.sleep(0.15)
# Verify
tx({"msg_type":"ping","src":0xFF,"dst":0x99})
time.sleep(0.15)
pong = [m for m in rx() if m.get('msg_type')=='pong' and m.get('src')==0x99]
print(f"  Controller at 0x99: {bool(pong)}")

# ── Step 3: Start robot and relay validation ──
print("\n[3] Starting robot, relaying validation...")
rx()

# Check board state first
s = st()
print(f"  Initial pos: {s['pos']}, flag at [4,8]")

requests.get(SERVER+"/start")

# Wait for validate
for _ in range(40):
    msgs = rx()
    v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL]
    if v:
        challenge = v[0]['challenge']
        print(f"  Robot challenge: {challenge[:20]}...")
        # Forward to controller at 0x99
        tx({"msg_type":"validate","src":ROBOT,"dst":0x99,"challenge":challenge})
        break
    time.sleep(0.15)
else:
    print("[!] No validate from robot")
    sys.exit(1)

# Wait for ack_validate + key_exchange
time.sleep(0.4)
msgs = rx()
ackv = [m for m in msgs if m.get('msg_type')=='ack_validate']
keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']

print(f"  ack_validate: {bool(ackv)}, key_exchange: {bool(keyx)}")

if not keyx:
    # Keep polling
    for _ in range(20):
        time.sleep(0.15)
        msgs = rx()
        keyx = [m for m in msgs if m.get('msg_type')=='key_exchange']
        if keyx: break
    else:
        print("[!] No key_exchange - robot may be stuck without validation")
        sys.exit(1)

# ── Step 4: MITM DH key exchange ──
robot_pub = bytes.fromhex(keyx[0]['key'])
print(f"  Robot pub: {robot_pub.hex()[:32]}...")

# Inject our key (don't forward to controller)
tx({"msg_type":"ack_key_exchange","src":CTRL,"dst":ROBOT,"key":our_pub.hex()})
our_shared = monocypher.key_exchange(our_priv, robot_pub)
print(f"  Our shared key: {our_shared.hex()[:32]}...")

# ── Step 5: Intercept secure channel, inject custom movement ──
print("\n[4] Secure channel attack...")

# Wait for secure_data from robot
for _ in range(40):
    msgs = rx()
    sd = [m for m in msgs if m.get('msg_type')=='secure_data' and m.get('dst')==CTRL]
    if sd:
        plain = decrypt(sd[0]['encrypted'], our_shared)
        if plain is None:
            print("[!] Decrypt failed - DH key mismatch")
            sys.exit(1)
        inner = json.loads(plain)
        print(f"  Robot sent: msg='{inner['message']}', nonce={inner['nonce']}")
        print(f"  Robot HMAC: {inner['hmac'][:40]}...")
        print(f"  Oracle HMAC: {oracle.get('get_movement','?')[:40]}...")

        keys_match = inner['hmac'] == oracle.get('get_movement')
        print(f"  HMAC keys match: {keys_match}")

        # Send bad ack so robot falls through to recv_secure_data (nonce stays 0)
        bad_ack = json.dumps({"message":"","nonce":0,"hmac":"0"*128})
        tx({"msg_type":"secure_data_ack","src":CTRL,"dst":ROBOT,
            "encrypted":encrypt(bad_ack, our_shared)})
        print("  Sent bad ack")
        break
    time.sleep(0.15)
else:
    print("[!] No secure_data from robot")
    sys.exit(1)

# Robot now in recv_secure_data, nonce=0. Wait for secure_data_request
time.sleep(0.6)
for _ in range(20):
    msgs = rx()
    sdr = [m for m in msgs if m.get('msg_type')=='secure_data_request']
    if sdr:
        print(f"  Robot sent secure_data_request")
        break
    time.sleep(0.1)

# Send custom movement at nonce=0 using oracle HMAC
def send_cmd(cmd):
    """Send a movement command at nonce=0."""
    if cmd not in oracle:
        print(f"  [!] No oracle HMAC for '{cmd}'")
        return False
    inner = json.dumps({"message":cmd,"nonce":0,"hmac":oracle[cmd]})
    tx({"msg_type":"secure_data_response","src":CTRL,"dst":ROBOT,
        "encrypted":encrypt(inner, our_shared)})
    print(f"  Injected '{cmd}'")
    return True

# First move: south to reach [9,0], then we'll need a new session for next move
cmd = "south"
send_cmd(cmd)

time.sleep(3)
s = st()
print(f"\n[5] After '{cmd}': pos={s['pos']}, running={s['running']}")
print(f"  Flag: {s['flag']}")
print(f"  Log: {s['log'][-3:]}")
