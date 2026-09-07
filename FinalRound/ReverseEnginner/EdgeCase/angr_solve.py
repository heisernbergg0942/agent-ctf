import angr, claripy, sys, logging
logging.getLogger('angr').setLevel(logging.ERROR)

proj = angr.Project('./edge_case', auto_load_libs=False)
base = proj.loader.main_object.mapped_base

FIND = base + 0x12a1   # after puts("[+] Accepted."), eax=0
AVOID = base + 0x1238  # lea "Rejected." (both reject paths funnel here)

flag_chars = [claripy.BVS(f'c{i}', 8) for i in range(18)]
flag = claripy.Concat(*flag_chars) if False else None

argv1 = claripy.Concat(*flag_chars, claripy.BVV(0, 8))

state = proj.factory.entry_state(args=['./edge_case', argv1], add_options={
    angr.options.LAZY_SOLVES,
    angr.options.SYMBOL_FILL_UNCONSTRAINED_MEMORY,
    angr.options.SYMBOL_FILL_UNCONSTRAINED_REGISTERS,
})

for c in flag_chars:
    state.solver.add(c >= 0x20, c <= 0x7e)

simgr = proj.factory.simulation_manager(state)
print("starting explore, base=", hex(base), "FIND=", hex(FIND), "AVOID=", hex(AVOID), flush=True)

import time
t0 = time.time()
simgr.explore(find=FIND, avoid=AVOID)
print("explore done in", time.time()-t0, "s", flush=True)
print("found:", simgr.found, flush=True)
print("active:", len(simgr.active), "avoided:", len(simgr.avoid) if hasattr(simgr,'avoid') else '?', flush=True)

if simgr.found:
    s = simgr.found[0]
    flagval = s.solver.eval(argv1, cast_to=bytes)
    print("FLAG INPUT:", flagval, flush=True)
else:
    print("NOT FOUND", flush=True)
