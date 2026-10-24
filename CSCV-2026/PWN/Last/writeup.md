# sinkhole — V8 Maglev JIT challenge (CSCV-2026 / SVATTT, PWN)

## Category
PWN / Browser (V8 JIT exploitation)

## Summary
`sinkhole` ships a **patched Chromium 153.0.8010.0 (V8 15.3.71)** plus the full
matching V8 source. The patch adds **two new optimization phases to the Maglev
JIT**, both enabled by default and both gated on
`graph->num_blocks() > 1024`:

1. **`MaglevStoreSink`** (`src/maglev/maglev-store-sink.cc`) — the primary,
   name-giving bug. It hoists (actually *sinks*) an elements-kind transition and
   the following element store out of a loop **preheader** and appends them to
   the **end of the loop header**, invalidating the graph-builder's assumption
   that the transition dominates the header.
2. **`MaglevSmiCheckElimination`** (`src/maglev/maglev-smi-check-elimination.cc`)
   — replaces `CheckedObjectToIndex` / `CheckedSmiUntag` with `UnsafeSmiUntag`
   graph-wide for any index that feeds *any* `CheckInt32Condition` bounds check,
   which is unsound because `CheckedObjectToIndex` also converts HeapNumbers.

The bot visits one attacker http(s) URL headless with

```
chrome --headless=new --no-sandbox --disable-gpu \
       --js-flags="--no-memory-protection-keys --expose-cage-base" <url>
```

and the flag is `/flag` (mode 600, owner `ctf`). `cageBase()` is exposed so the
exploit needs no separate pointer-compression infoleak, and
`--no-memory-protection-keys` re-enables RWX WASM code pages for the standard
shellcode stage.

**Status: vulnerability confirmed and trigger reproduced locally; full RCE
(flag) not completed.** See *Result / status* at the bottom — the write-up is
deliberately honest about what is proven versus what remains.

## Steps

### 1. Triage
`candidate.7z` (178 MB) contains:

| Path | Contents |
|---|---|
| `candidate/chrome/` | challenge Chromium build (`chrome`, 515 MB, not stripped) |
| `candidate/v8-src/` | **full patched V8 source** (V8 15.3.71) |
| `candidate/deploy/` | `Dockerfile`, `bot.py`, `policy.json` |
| `candidate/README.md`, `STORY.md` | description |

`bot.py` reads an http/https URL, launches headless Chrome for 45 s as user
`ctf`, then SIGKILLs it. `policy.json` blocks `file://`/`chrome://`.

### 2. Recovering the patch
Because the source is the *patched* tree, the patch was recovered by diffing
against pristine V8 **tag `15.3.71`** (commit
`c3e736e5bd2264c5a62749f05ed0b57702c97144`):

```bash
git clone --depth 1 --branch 15.3.71 --filter=blob:none --sparse \
    https://chromium.googlesource.com/v8/v8.git v8-upstream
cd v8-upstream && git sparse-checkout set src
diff -rq v8-upstream/src <challenge>/v8-src/src
```

The complete diff is small and unambiguous:

```
src/flags/flag-definitions.h
src/maglev/maglev-compiler.cc
src/maglev/maglev-phase.h
src/maglev/maglev-smi-check-elimination.cc   (NEW)
src/maglev/maglev-smi-check-elimination.h    (NEW)
src/maglev/maglev-store-sink.cc              (NEW)
src/maglev/maglev-store-sink.h               (NEW)
src/extensions/cage-base-extension.{cc,h}    (NEW, infrastructure)
src/d8/d8.cc                                 (harden_shell, infrastructure)
src/init/bootstrapper.cc                     (cageBase() install)
```

`flag-definitions.h` adds `maglev_smi_check_elimination=true`,
`maglev_store_sink=true`, `expose_cage_base`, `harden_shell`, and flips
`maglev_licm` from an experimental feature to a default-on bool (this matters:
`need_checkpointed_loop_entry()` returns true when `maglev_licm` is on, which is
what produces the `CheckpointedJump` the sink requires).

### 3. MaglevStoreSink — the vulnerability
```cpp
bool MaglevStoreSink::TrySinkIntoLoop(BasicBlock* header) {
  if (!header->is_loop()) return false;
  if (header->predecessor_count() != 2) return false;
  BasicBlock* preheader = header->predecessor_at(0);
  if (preheader->successors().size() != 1) return false;
  auto* entry = preheader->control_node()->TryCast<CheckpointedJump>();
  if (entry == nullptr) return false;

  ZoneVector<Node*>& pn = preheader->nodes();
  int from = -1, to = -1;
  for (int i = 0; i < (int)pn.size(); i++) {
    if (pn[i] == nullptr) continue;
    if (IsSinkableTransition(pn[i])) from = i;            // TransitionElementsKind{,OrCheckMap}
    if (from >= 0 && IsElementStore(pn[i])) { to = i; break; }  // StoreFixedArrayElement*
  }
  if (from < 0 || to < 0) return false;

  for (int i = from; i <= to; i++) {
    Node* n = pn[i];
    if (n == nullptr) continue;
    if (n->properties().has_eager_deopt_info())
      n->CopyEagerDeoptInfoOf(entry, zone_);
    n->set_owner(header);
    header->nodes().push_back(n);     // <-- appended AFTER the header's own nodes
    pn[i] = nullptr;
  }
  return true;
}

void MaglevStoreSink::Run() {
  if (graph_->num_blocks() <= kSmallFunctionMaxBlocks) return;  // kSmallFunctionMaxBlocks = 1024
  for (BasicBlock* block : graph_->blocks()) { if (block) TrySinkIntoLoop(block); }
}
```

**Why it is unsound.** During graph building the loop header is compiled with
the map/elements-kind knowledge established by the preheader's
`TransitionElementsKind` (KnownNodeAspects). After the sink, on the **first
iteration** the header's own nodes execute *before* the moved transition, so the
array still has its **pre-transition** elements kind while the header performs
accesses that assume the post-transition kind. The intended primitive is a
`PACKED_DOUBLE` → `PACKED_ELEMENTS` transition:

```js
a = [1.1, controlled_double, ...];   // PACKED_DOUBLE / FixedDoubleArray
// preheader: a[0] = obj;   -> TransitionElementsKind(DOUBLE->ELEMENTS) + tagged store
// header:    x = a[1];     -> should be a TAGGED load, runs on the still-double array
```
`x` then is the raw double bits reinterpreted as a compressed tagged pointer
(**fakeobj**); writing an object and reading it back as a double gives
**addrof**. With `cageBase()` no infoleak is required.

### 4. Trigger conditions (all required)
* function with **> 1024 Maglev basic blocks** — e.g. 600 `if/else` "filler"
  pairs (`if ((i ^ count) & 1) { sink += i; } else { sink -= i; }`);
* a loop whose **immediate preheader** contains `TransitionElementsKind{,OrCheckMap}`
  followed by a `StoreFixedArrayElement{,With/NoWriteBarrier}` and whose control
  node is a **`CheckpointedJump`**;
* the loop header must have exactly 2 predecessors (entry + latch);
* the loop must **not be peeled**, otherwise no `CheckpointedJump` is emitted.
  Loop peeling (default on, `maglev-loop-peeling-max-size=400`) is skipped for a
  loop body of roughly ≥150 nodes — a big arithmetic body (no calls, to preserve
  the map knowledge) achieves this;
* warm up until Maglev tiers up.

### 5. Confirmed local reproduction
Verified on the shipped `chrome` binary. Dumping the IR with
`--js-flags="--trace-maglev --maglev-print-filter=vuln"`:

* **`MaglevSmiCheckElimination` runs**: with a 1200-case `switch` plus
  `arr[idx] = 1`, `--trace-maglev-smi-check-elimination` prints
  `[maglev-sce] narrowed 1 guarded index conversions`.
* **`MaglevStoreSink` runs and moves nodes**: between the `"Maglev graph
  building"` and `"Store sink"` phases the nodes

  ```
  id=3613 TransitionElementsKindOrCheckMap        block 1501 -> 1502
  id=3619 StoreFixedArrayElementWithWriteBarrier  block 1501 -> 1502
  id=3620 CheckpointedJump (preheader)            block 1501 (stays)
  ```

  i.e. the transition+store leave the preheader (1501) and are appended to the
  loop header (1502).
* **A second trigger shape** (transition+store in preheader, `a[1]` read *in the
  preheader after the store*) makes the sink produce an invalid graph and the
  register allocator aborts:
  `# Fatal error / # Check failed: is_loadable().` in
  `StraightForwardRegisterAllocator::AssignFixedInput()` — a clean local DoS PoC.

### 6. Remote
`nc 113.20.103.216 31337` is live and asks for an http(s) URL. Direct inbound to
the analyst host is NAT-blocked (a hosted page was not fetched by the bot), so
exfiltration would require a publicly reachable collector.

## Reproduce
```bash
# 1. static diff (needs network)
git clone --depth 1 --branch 15.3.71 --filter=blob:none --sparse \
    https://chromium.googlesource.com/v8/v8.git /tmp/v8-upstream
cd /tmp/v8-upstream && git sparse-checkout set src
diff -rq /tmp/v8-upstream/src CSCV-2026/PWN/Last/cand/candidate/v8-src/src

# 2. confirm the sink fires (writes a big IR JSON; inspect the
#    "Store sink" phase for the transition/store moving preheader -> header)
cd CSCV-2026/PWN/Last
./cand/candidate/chrome/chrome --headless=new --no-sandbox --disable-gpu \
  --disable-dev-shm-usage \
  --js-flags="--trace-maglev --maglev-print-filter=vuln --trace-maglev-file-prefix=o" \
  --dump-dom file://$PWD/exploit/index.html

# 3. confirm SmiCheckElimination
./cand/candidate/chrome/chrome --headless=new --no-sandbox --disable-gpu \
  --js-flags="--trace-maglev-smi-check-elimination --trace-maglev-graph-building" \
  --dump-dom file://$PWD/exploit/sce.html

# 4. remote submission mechanism
python3 exploit/solve.py --host 113.20.103.216 --port 31337 \
  --url http://<public-host>:8088/
```

## Flag
**Not obtained.** The bot is reachable and the vulnerability is confirmed and
triggered, but the full renderer-RCE chain was not completed within this run
(see below), so no flag was read.

---

## Result / status
* **Vulnerability: confirmed.** Both injected passes located, explained, and
  their activation conditions reproduced; the `StoreSink` node move was observed
  directly in the Maglev IR.
* **Store-sink firing: confirmed** (blocks 1501 → 1502).
* **Local DoS PoC: confirmed** (`is_loadable()` fatal in the Maglev register
  allocator for the preheader-read variant).
* **Renderer RCE / flag: not achieved.** Concrete blocker: in the natural
  trigger the loop header already carries a `CheckMaps(a)` for the element
  access. `--trace-maglev-kna` shows the **transition target map itself is
  `[unstable]`** at the loop header
  (`- a: type=JSArray, maps={ ...<Map[16](PACKED_ELEMENTS)> } [unstable]`), which
  makes `side_effects_require_invalidation` true and forces `BuildCheckMaps` to
  re-emit a runtime check. On iteration 1 (array still `PACKED_DOUBLE`) that
  check deopts instead of doing the confused tagged load. This held for
  DOUBLE→ELEMENTS and SMI→ELEMENTS, HOLEY/local/global arrays, and after
  50k/200k warmup. The variant that removes the header access (read `a[1]` in
  the preheader) trips the same node move into an invalid graph and aborts the
  compiler. 54 further combinations of array kind (SMI/DOUBLE/ELEMENTS,
  packed+holey), store kind (object/double/smi) and access site (header /
  preheader, index 0/1/2) reproduced only correct values. Turning the confirmed
  invalid node move into a *valid but wrong* graph — and then
  addrof/fakeobj → arbitrary R/W → WASM shellcode → `/flag` → exfil — is the
  remaining work.

### Failure autopsy
* `wrong_hypothesis` — the prior analysis assumed the loop header's element
  access would be emitted **unchecked** ("body accesses have NO CheckMaps").
  That is false for the natural structure: `BuildCheckMaps` emits a header
  `CheckMaps(a, [PACKED_ELEMENTS])` because the transition target map is
  `[unstable]` (KNA-confirmed), so the map knowledge is marked stale.
* `bad_tool_usage` — early attempts used a small peeled loop, so
  `CheckpointedJump` was never emitted and the sink silently did nothing. The
  fix (unpeelable loop body / `maglev_loop_peeling`) was found empirically by
  grepping dumped IR for `CheckpointedJump`.
* Full RCE chain not reached within budget (see `exploit/NOTES.md`).
