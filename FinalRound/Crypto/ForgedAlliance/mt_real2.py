#!/usr/bin/env python3
"""Run the symbolic MT recovery against real captured nonces, sweeping strides."""
import json, sys
from mt_solve import attack, state_from_bits, MT

fn = sys.argv[1] if len(sys.argv) > 1 else "sigs2.json"
sid = int(sys.argv[2]) if len(sys.argv) > 2 else 0
strides = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(3, 17))

d = json.load(open(fn))
sigs = [s for s in d["sigs"] if s["signer_id"] == sid]
for s in sigs:
    m = json.loads(bytes.fromhex(s["msg"]))
    s["doc"], s["mnonce"] = m["doc"], m["nonce"]
sigs.sort(key=lambda x: x["doc"])
ORDER = sys.argv[4] if len(sys.argv) > 4 else "big"
nonces = [int.from_bytes(bytes.fromhex(s["mnonce"]), ORDER) for s in sigs]
print(f"{fn} signer {sid}: {len(nonces)} nonces, docs {sigs[0]['doc']}..{sigs[-1]['doc']}")

USE = min(300, len(nonces) - 5)
for stride in strides:
    for off in (0, 1, 2):
        sol = attack(nonces[:USE], stride, offset=off, verbose=False)
        if sol is None:
            print(f"  stride {stride:>2} off {off}: inconsistent")
            continue
        st = state_from_bits(sol.solve())
        mt = MT(st, idx=624)
        good = 0
        for i in range(USE):
            v = mt.bits80()
            if stride > 3:
                mt.skip(stride - 3)
            good += (v == nonces[i])
        print(f"  stride {stride:>2} off {off}: CONSISTENT, reproduced {good}/{USE}", flush=True)
        if good == USE:
            print("  *** MT STATE RECOVERED ***")
            json.dump({"stride": stride, "offset": off, "state": st},
                      open(f"mtstate_{sid}.json", "w"))
            sys.exit(0)

