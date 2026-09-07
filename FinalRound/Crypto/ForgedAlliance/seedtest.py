#!/usr/bin/env python3
"""Is the bus RNG seeded with something guessable (constant / time / session id)?"""
import json, random, re, time, sys
from pwn import remote, context

context.log_level = "error"
io = remote("54.169.167.140", 31429)
b = io.recvuntil(b"END_COUNCIL_JSON", timeout=20).decode()
council = json.loads(re.search(r"BEGIN_COUNCIL_JSON(.*?)END_COUNCIL_JSON", b, re.S).group(1))
sess = council["session"]
now = int(time.time())

nonces = []
for _ in range(3):
    io.sendline(b"1 0")
    blob = b""
    while b'"used"' not in blob:
        blob += io.recv(timeout=10)
    sg = json.loads(re.search(r'\{"left".*?\}', blob.decode()).group(0))
    nonces.append(json.loads(bytes.fromhex(sg["msg"]))["nonce"])
io.sendline(b"q"); io.close()
print("session", sess, "first nonces", nonces, flush=True)
first = nonces[0]

def draws(rng):
    """plausible ways the first visible nonce could be produced"""
    out = {}
    r = random.Random(); r.setstate(rng.getstate())
    out["getrandbits(80)"] = "%020x" % r.getrandbits(80)
    r.setstate(rng.getstate())
    out["randbytes(10)"] = r.randbytes(10).hex()
    r.setstate(rng.getstate())
    out["token_hex-ish"] = "".join(r.choice("0123456789abcdef") for _ in range(20))
    return out

cands = [0, 1, 42, 1337, 2026, 12345, 31429, 0xdeadbeef]
cands += [now - i for i in range(0, 400)]           # time-based seeds
seeds = [(str(c), c) for c in cands]
seeds += [(sess, sess), ("FA", "FA"), (sess.encode().hex(), sess.encode())]

hit = None
for label, sd in seeds:
    try:
        rng = random.Random(sd)
    except Exception:
        continue
    for how, val in draws(rng).items():
        if val == first:
            hit = (label, how)
            print("SEED MATCH:", label, how, flush=True)
if not hit:
    print("no guessable seed matched")
