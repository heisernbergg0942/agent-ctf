#!/usr/bin/env python3
"""Look for shared/repeating RNG structure: visible msg-nonce collisions,
and r-sequence alignment between signer pairs at any offset."""
import json, collections

d = json.load(open("sigs.json"))
sigs = d["sigs"]
for s in sigs:
    m = json.loads(bytes.fromhex(s["msg"]))
    s["doc"], s["mnonce"] = m["doc"], m["nonce"]

print("total", len(sigs))
c = collections.Counter(s["mnonce"] for s in sigs)
print("repeated msg-nonces:", [k for k, v in c.items() if v > 1] or "none")

by = collections.defaultdict(list)
for s in sigs:
    by[s["signer_id"]].append(s)

# r-sequence alignment at any offset between every signer pair
print("== r alignment between signer pairs (any offset) ==")
hits = 0
for i in range(7):
    for j in range(i + 1, 7):
        ri = [x["r"] for x in by[i]]
        rj = set(x["r"] for x in by[j])
        common = [x for x in ri if x in rj]
        if common:
            hits += 1
            print(f"  signers {i},{j} share {len(common)} r values")
print("pairs sharing r:", hits)

# does msg-nonce hex look byte-aligned/short-period? show a few per signer
print("== sample msg-nonces (signer 0 vs 1, in order) ==")
for i in range(5):
    print("  ", by[0][i]["doc"], by[0][i]["mnonce"], "|", by[1][i]["doc"], by[1][i]["mnonce"])
