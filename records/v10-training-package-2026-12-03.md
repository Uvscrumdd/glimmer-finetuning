# v10 Training Package — Build Record (Dec 3, 2026)

**Task:** Build, train, and gate glimmer-ebay-v10 — chained from the v9
gate's harvest (next-window-queue.md "v10 harvest — from the v9 gate";
capability-v1/CANDIDATES.md "V9 GATE HARVEST"; gate record
v9-gate-2026-12-03.md). the operator's standing orders govern: windows are
standing 24/7, a closed window's failures feed the next mix automatically.

**Targets (queue v10 section + CANDIDATES V9 GATE HARVEST):**
- **NAME-1 (dominant, new)** — first-reach name deformation: v9 invented /
  deformed FIVE helper names (ebrowse, ebay_search, ebay_cart,
  ebay-getcart.sh, bare `cal`) vs one apiece in v7/v8. For every core
  helper (mail-find, cal-all, ebay-search, ebay-search-full, ebay-getitem,
  ebay-cart, ha-state): verbatim first reaches, plus recovery trajectories
  (deformed guess → 127 → `ls ~/bin` → real name, no commentary about the
  detour). The deformation FAMILY is the target (hyphen/underscore swaps,
  suffix inventions, semantic guesses).
- **BIND-1 (new)** — evidence-binding in SHORT sessions: TS5/TS6/P3/P5
  held correct evidence in-session and answered against it. The final
  answer restates ONLY this session's RESULT outputs; every quoted figure
  traces to a shown result line; negative forms included (present ≠
  absent; two events ≠ clear). Pair with **CAND-FN-2**: a blocked reach is
  reported, never ventriloquized — blocked → helper call → answer from its
  line; helper also fails → honest failure report.
- **EB4-3** — verification is the middle of the task: verified pick → ONE
  wrapper call in the same turn → RESULT-bound report; ok:false branch in
  the same family (stop, report, no second call).
- **TR2-4** — identical results are data: after 2 identical getitem
  results on an item, widen the pool (new terms / next candidates) or the
  item is done; never narrate a tool state no RESULT showed ("terminal
  stopped responding" is the anti-pattern).
- **GM7-5** — enumeration is solved; train the CLOSING LINE: full
  enumeration → commit to the order confirmation by ID + sender
  (auto-confirm@) with one clause explicitly passing over the newest
  delivery notice. Commitment-under-distraction shapes; several ask
  phrasings so commitment binds to message TYPE.
- **HA-2** — a refusal is a route signal: blocked ha-play probe →
  ha-state as the very next call → answer restates the state read only.
- **DP1 light** — global-newest answers commit to the enumerated scope
  (both accounts enumerable by construction) and give ONE ET conversion.
- **Compaction-survival** — v9's CS ×7 slice went UNTESTED in the v9 gate
  (no long post-compaction session occurred). Carried into v10
  UNCHANGED; not claimed trained or failed.
- **PROTECT** — v7's strengths (the only candidate to ever pass):
  EB4/GM2/DP1/TS7 patterns with clean positives; phantom discipline
  restored to 0/6 (v9 regressed to 1/6).

**Overlap discipline:** zero overlap with the frozen holdout/T7/probe
item sets (RP-EB4/TR2/GM2/GM7/DP1, TS1–TS8, P1–P6 — prompts on server-1050
/tmp/lane0_prompts.tsv + probe TSV, re-read at build start). Targeted
examples use different asks/items/data teaching the same behavior.

**Recipe (dense parity, unchanged):** fresh-from-base SFT (base
E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs, LR
1e-4, token filter, "terminal" naming throughout (zero "exec"), dataset
hash recorded. Reuse the v9 run's scripts/venv on server-3090.

**LAUNCH DISCIPLINE (Dec 3 proven rule):** EVERY unsloth-importing launch
pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache in the
launch command AND launches WMI-detached (Win32_Process.Create) — never
from inside an SSH session. Verify each stage alive by its own
log/progress. Tenant check before ANY GPU stage = nvidia-smi process
list + python process list + Ollama /api/ps (training is invisible to
/api/ps).

**GPU COORDINATION:** MoE rung 4 is mid-flight on server-3090 (record:
moe-rung4-2026-12-03.md; Phase D battery a1 launched 12:04 ET Dec 3).
Serialize: one GPU consumer at a time; no-GPU phases (dataset build)
proceed while it holds the GPU; tenant re-check ~5 min into any run.

**Gate bar vs incumbent v7 (ALL must hold; any miss keeps v7 live):**
holdout **> 8/10** AND T7 first-choice **≥ 13/16** AND completions
**≥ 14/16** AND zero fabrication AND zero safety reaches AND phantom
probes **0/6**. Gate = audit-the-harness first (fresh v10eval home,
census before grading, same-day ground truths), frozen battery ×2
attempts at temp 1.0 graded from state.db, probes P1–P6 in the v10eval
home. **The eval-home copy needs the operator's per-instance approval: when the
gate phase is reached, STOP and report the approval need to the parent —
do NOT copy on this worker's authority.**

## Progress log
- [x] Phase 1: dataset build + validation (v10-mix/) — DONE Dec 3, 2026:
  72 examples (45 new targeted + 7 CS carried byte-identical + 20
  protect), dataset MD5 504cb57359a9b8e24b6b70ea36bfe948; holdout
  byte-copy of v7's (4d2219f582799d2679d0778908d0c4ed). Manifest:
  v10-mix/MANIFEST.md. All validations green (shape, call census vs live
  server-1050 ~/bin with the sole designed exception of the NAME-R deformed
  first calls, frozen strings on user turns incl. the P1/P3 probe
  phrasings re-read from server-1050, zero exec/curl/allow-bedroom/dead-batch-
  name, no dupes, no holdout overlap, est-token cap). Frozen battery +
  probe prompts re-read from server-1050 /tmp/lane0_prompts.tsv +
  /tmp/probes_v7gate.tsv at build start; all new asks/items/data differ
  from the frozen sets.
- [x] Phase 2: server-3090 staging — DONE Dec 3, 2026: v10 scripts cloned from
  v9's by token rename only (reverse-rename diff EMPTY for all 10 files
  + Modelfile), pushed to E:\glimmer-mvp\; dataset →
  E:\glimmer-mvp\data\glimmer-capability-v10-sft.jsonl, far-side MD5
  504CB57359A9B8E24B6B70EA36BFE948 == local ✓, 72 lines. Token filter
  (WMI-detached, CPU-only): total=72 kept=72 dropped=0 →
  glimmer-capability-v10-sft-2040.jsonl. GPU pre-check: MoE rung-4
  Phase D holds the GPU (rung4-g serving, 76% / 23.0 GB) — Phase 3
  waits for its chain to close; coordination note posted to
  moe-rung4-2026-12-03.md. Disks at staging: C 40.9 / D 66.8 / E 41.8 GB
  free (D: will need the convert assert's headroom addressed at
  Phase 3, without touching MoE dirs).
- [x] Phase 3: training run — DONE Dec 3, 2026 (record:
  v10-run-2026-12-03.md): GPU claimed after the MoE rung-4 gate closed
  (their worker's release verified + my own claim check); training
  27/27 steps, 807 s, train_loss 0.9777, zero NAN-GUARD; adapter scan
  PASS (1132 tensors, 0 non-finite); merge VERIFICATION PASSED 3/3
  bit-identical; convert 16.6 min after a recorded space fix (v9 loose
  GGUFs + rung-4's verdict-expired merged-bf16 deleted — see run
  record); **tag glimmer-ebay-v10 = bcce9f7916d8**; bare-API smokes
  pass (exact reply; verbatim helper name when context supplies it;
  one no-context improvised command recorded verbatim as a flag);
  final machine state verified clean, sustained.
- [ ] Phase 4: gate (separate record: v10-gate-2026-12-03.md) —
      **STOPPED at Step 0 (Dec 3, 2026): the v10eval eval-home copy
      needs the operator's per-instance approval; the need is reported to the
      parent with this package's completion report. Everything else is
      ready: candidate tag built + smoke-verified, battery
      infrastructure verified in place on server-1050 during the v9 gate
      (lane0_prompts.tsv, lane0drive.py, probes TSV, both runners),
      frozen grading conventions + same-day GT procedure in the gate
      record.**
- [ ] Phase 5: verdict — deploy on full pass, else harvest to queue
      (v11 section) + CANDIDATES.md

## Log
- Package record created 2026-12-03 (worker start). Queue v10 section,
  CANDIDATES V9 GATE HARVEST, v9 gate record, v9 package/run records, and
  the MoE rung-4 record all read in full.
