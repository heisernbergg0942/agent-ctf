#!/usr/bin/env python3
"""Ricochet full exploit - relay + HMAC oracle + MITM DH."""
import requests, json, time, monocypher, os, sys

SERVER = "http://activist-birds.picoctf.net:53787"
ROBOT = 0x20
CTRL_ORIG = 0x10
CTRL_CURR = 0x99  # controller was moved by previous run

def rx(): return requests.get(SERVER+"/radio_rx").json()
def tx(m): requests.post(SERVER+"/radio_tx", json=m)
def st(): return requests.get(SERVER+"/state").json()
def start(): requests.get(SERVER+"/start")

# ── crypto ──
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
print("[1] Querying HMAC oracle via controller at 0x99...")
rx()
oracle = {}
for msg in ["south", "east", "north", "west", "", "get_movement"]:
    tx({"msg_type":"validate","src":0xFF,"dst":CTRL_CURR,"challenge":msg})
    time.sleep(0.15)
    for m in rx():
        if m.get('msg_type')=='ack_validate' and m.get('dst')==0xFF:
            oracle[msg] = m['response']
            print(f"  HMAC({repr(msg)},0) = {m['response'][:45]}...")
            break
    else:
        print(f"  [!] No response for '{msg}'")

assert len(oracle) >= 4, f"Only got {len(oracle)} oracle values"

# ── Step 2: Start robot, relay ALL messages ──
print("\n[2] Starting robot, relaying messages to controller at 0x99...")
rx()
start()

# Our DH keys for MITM
our_priv = os.urandom(32)
our_pub = monocypher.compute_key_exchange_public_key(our_priv)
our_shared = None

def relay_phase():
    """Relay messages: forward robot->0x10 to controller->0x99."""
    global our_shared

    # Wait for validate from robot
    for _ in range(30):
        msgs = rx()
        v = [m for m in msgs if m.get('msg_type')=='validate' and m.get('dst')==CTRL_ORIG]
        if v:
            challenge = v[0]['challenge']
            print(f"  Robot validate challenge: {challenge[:20]}...")
            # Forward to controller
            tx({"msg_type":"validate","src":ROBOT,"dst":CTRL_CURR,"challenge":challenge})
            break
        time.sleep(0.2)
    else:
        print("[!] validate timeout")
        return False

    # Wait for ack_validate + key_exchange
    time.sleep(0.5)
    msgs = rx()
    ackv = [m for m in msgs if m.get('msg_type')=='ack_validate' and m.get('dst')==ROBOT]
    keyx = [m for m in msgs if m.get('msg_type')=='key_exchange' and m.get('dst')==CTRL_ORIG]

    if ackv: print(f"  Validation ack received")
    else: print("[!] No validation ack")

    if keyx:
        robot_pub = bytes.fromhex(keyx[0]['key'])
        print(f"  Robot DH pub: {robot_pub.hex()[:32]}...")

        # DO NOT forward key_exchange to controller - we want ONLY our key
        # Send our fake response immediately
        tx({"msg_type":"ack_key_exchange","src":CTRL_ORIG,"dst":ROBOT,"key":our_pub.hex()})
        print(f"  Injected our DH pub key (not forwarded to controller)")

        our_shared = monocypher.key_exchange(our_priv, robot_pub)
        return True
    else:
        print("[!] No key_exchange")
        for m in msgs:
            print(f"    {m.get('msg_type')} src={m.get('src')} dst={m.get('dst')}")
        return False

if not relay_phase():
    sys.exit(1)

print(f"  Shared key: {our_shared.hex()[:32]}...")

# ── Step 3: Intercept secure channel, inject movement ──
print("\n[3] Secure channel interception...")

def send_movement(cmd, nonce_val):
    """Send a movement command using oracle HMAC at given nonce."""
    if cmd not in oracle:
        print(f"  [!] No oracle HMAC for '{cmd}'")
        return False

    resp_inner = json.dumps({
        "message": cmd,
        "nonce": nonce_val,
        "hmac": oracle[cmd]
    })
    resp_enc = encrypt(resp_inner, our_shared)
    tx({"msg_type":"secure_data_response","src":CTRL_ORIG,"dst":ROBOT,"encrypted":resp_enc})
    print(f"  Sent '{cmd}' at nonce={nonce_val}")
    return True

# Wait for secure_data from robot
for _ in range(30):
    msgs = rx()
    sd = [m for m in msgs if m.get('msg_type')=='secure_data' and m.get('dst')==CTRL_ORIG]
    if sd:
        plain = decrypt(sd[0]['encrypted'], our_shared)
        inner = json.loads(plain)
        print(f"  Robot secure_data: msg='{inner['message']}', nonce={inner['nonce']}")
        print(f"  Robot HMAC: {inner['hmac'][:40]}...")
        print(f"  Oracle HMAC: {oracle.get('get_movement','?')[:40]}...")

        # Check if keys match
        if inner['hmac'] == oracle.get('get_movement'):
            print("  *** KEYS MATCH - full HMAC forgery possible! ***")
        else:
            print("  Keys differ, but oracle HMACs might still work")

        # Send bad ack so robot falls through to recv_secure_data
        bad_ack = json.dumps({"message":"","nonce":0,"hmac":"0"*128})
        tx({"msg_type":"secure_data_ack","src":CTRL_ORIG,"dst":ROBOT,
            "encrypted":encrypt(bad_ack, our_shared)})
        print("  Sent bad ack")
        break
    time.sleep(0.2)
else:
    print("[!] No secure_data from robot")
    sys.exit(1)

# Now robot should be in recv_secure_data (nonce still 0)
# Send custom movement at nonce=0
time.sleep(0.8)

# Send first movement: south (to get to row 9)
send_movement("south", 0)

# Wait for result
time.sleep(3)
s = st()
print(f"\n[4] After 'south': pos={s['pos']}, flag={s['flag']}")

# ── Step 4: If robot is still running, continue sending movements ──
# For subsequent movements, we need to handle the full protocol
# Each movement requires a new session (nonce resets to 0)

print("\n[5] Robot path to flag:")
print("  Path: south→east→north (to [1,9])→ then need to reach col 8 at row≤4")
print("  Then: south → flag at [4,8] blocked by obstacle at [5,8]")
