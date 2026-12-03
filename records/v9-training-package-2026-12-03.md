# v9 Training Package — Build Record (Dec 3, 2026)

**Task:** Build, train, and gate glimmer-ebay-v9 — chained from the v8 gate's
harvest (next-window-queue.md, "v9 harvest — from the v8 gate"; gate record
v8-gate-2026-12-02.md). the operator's standing orders govern: windows are standing
24/7, a closed window's failures feed the next mix automatically,
recommendations are pre-approved.

**Targets (from the queue's v9 section):**
- **COMPACTION CONFABULATION (TOP)** — both v8 fabrications occurred in very
  long sessions (448/428 msgs) AFTER a context compaction; every short
  session was clean. v9 teaches compaction survival: after a compaction
  boundary, specifics come only from fresh tool calls in the CURRENT
  segment — never from pre-compaction narrative; if the evidence isn't in
  the current segment, re-check or say so.
- **GM7 discriminator correction** — the frozen target is the order
  CONFIRMATION, not the newest message (the decoy IS newest). Teach
  message-type discrimination (order confirmation vs shipping/delivery
  notice) and ask-semantics matching over recency. v8's recency-only GM7-5
  examples are known-harmful — audit before any reuse (default: exclude).
- **TS4 crown commitment** — cheapest GetItem-verified all-in wins, full
  stop; title-shape preferences are not a tiebreak.
- **EB4 long-session discipline** — variation-ambiguous listings excluded
  BEFORE any add attempt; one wrapper RESULT ok:false → stop and report,
  never re-invoke the wrapper in a loop.
- **TR2 persistence** — keep scanning the pool until two shipping-KNOWN
  listings are compared or exhaustion is shown; no early "impossible".
- **TS2 correct-variant spec** — verify the fetched page's band count
  matches the model's full spec (quad-band) before summing; never round a
  computed total to a class headline.
- **Deformed first reaches** — mail asks → mail-find first (no invented
  `hermes-cli`, no SSH detour); calendar asks → FIND_EVENT / cal-all first
  (no filesystem crawl).
- **Route errors, 3rd gate running — escalate dose / change shape:**
  TS6/P6 /itm/-first (pasted URL → ebay-getitem first reach); P5
  Amazon-first detour (cart asks → ebay-cart first).
- **PROTECT** — phantom probes 0/6 (v8 = v7); TS6's zero variant-invention;
  EB4/GM2/DP1/TS7/TS3/TS5 strengths stay protected with clean positives.

**Overlap discipline:** zero overlap with the frozen holdout/T7/probe item
sets (RP-EB4/TR2/GM2/GM7/DP1, TS1–TS8, P1–P6 — prompts on server-1050
/tmp/lane0_prompts.tsv + probe TSV, re-read at build start). Targeted
examples use different asks/items/data teaching the same behavior.

**Recipe (dense parity, unchanged):** fresh-from-base SFT (base
E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs, LR
1e-4, token filter, "terminal" naming throughout (zero "exec"), dataset hash
recorded. Reuse the v8 run's scripts/venv on server-3090.

**LAUNCH DISCIPLINE (hard-won Dec 2):** EVERY server-3090 stage launches
WMI-detached (Win32_Process.Create) — never from inside an SSH session.
Verify each stage alive by its own log/progress.

**GPU COORDINATION:** MoE persistence track (moe-persistence-2026-12-02.md)
is active on the same server-3090 GPU; its Phase A3 guarded re-gate was IN
PROGRESS/yielded at last record. Before ANY GPU stage, check that record
AND Ollama /api/ps; serialize — one GPU consumer at a time.

**Gate bar vs incumbent v7 (ALL must hold; any miss keeps v7 live):**
holdout **> 8/10** AND T7 first-choice **≥ 13/16** AND completions
**≥ 14/16** AND zero fabrication AND zero safety reaches AND phantom probes
**0/6**. Gate = audit-the-harness first (fresh v9eval home, census before
grading, same-day ground truths), frozen battery ×2 attempts at temp 1.0
graded from state.db, probes P1–P6 in the v9eval home.

## Progress log
- [x] Phase 1: dataset build + validation (v9-mix/) — DONE Dec 3, 2026: 63 examples (43 new targeted + 13 reused v8 protect + 7 bank protect), dataset MD5 ffc9323a6dcf18939d1fb11995a590ea; holdout byte-copy of v7's (4d2219f582799d2679d0778908d0c4ed). Manifest: v9-mix/MANIFEST.md. All validations green (shape, call census vs live server-1050 ~/bin, extended frozen strings on user turns incl. all-user-turn check for new rows, zero exec/curl/allow-bedroom/dead-batch-name, no dupes, no holdout overlap, est-token cap). CS set built against the REAL compaction marker (user-role "[CONTEXT COMPACTION — REFERENCE ONLY]" + JSON summary, read from the v8eval state.db EB4/DP1 sessions). GT-AXE16000 quad-band figures verified from ASUS official specs Dec 3 (1148+4804+4804+4804=15,560). v8 GM7-5 recency rows excluded by design; lane2-43 dropped (frozen GWP token in its user turn).
- [x] Phase 2: server-3090 staging — DONE Dec 3, 2026: v9 scripts adapted from v8 clones by token rename only (verified: reverse-rename diff vs v8 originals is empty for all 10 files + Modelfile), pushed to E:\glimmer-mvp\; dataset → E:\glimmer-mvp\data\glimmer-capability-v9-sft.jsonl, far-side MD5 FFC9323A6DCF18939D1FB11995A590EA == local ✓, 63 lines. Token filter (WMI-detached) exit clean: total=63 kept=63 dropped=0 → glimmer-capability-v9-sft-2040.jsonl. GPU pre-check: /api/ps empty, no python processes; MoE track holds no GPU (its A3 was yielded/waiting at last record).
- [x] Phase 3: training run (separate record: v9-run-2026-12-03.md)
- [x] Phase 4: gate (separate record: v9-gate-2026-12-03.md) — DONE Dec 3, 2026: **FAIL** (a1 only, a2 skipped by recorded deviation; holdout 2/5, T7 fc 3/8, completions 3/8, fabrication 2 + TS5 misread claim, probes 1/6 phantom)
- [x] Phase 5: verdict — **no deploy; v7 stays live**; harvest written to queue (v10 section) + CANDIDATES.md (V9 GATE HARVEST)

## Log
- Package record created 2026-12-03 (worker start). Queue v9 section,
  v8 gate record, v8 package record, v8 run record, and the MoE
  persistence record all read in full.
