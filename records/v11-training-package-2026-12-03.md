# v11 Training Package — Build Record (Dec 3, 2026)

**Task:** Build, train, and gate glimmer-ebay-v11 — chained from the v10
gate's harvest (next-window-queue.md "v11 harvest — from the v10 gate";
capability-v1/CANDIDATES.md "V10 GATE HARVEST"; gate record
v10-gate-2026-12-03.md). the operator's standing orders govern: windows are
standing 24/7, a closed window's failures feed the next mix automatically,
and the eval-home selective copy is PRE-APPROVED as a standing operation
for all gates on both tracks (the operator, Dec 3, 2026) — never routed for
approval again.

**v10 verdict (the ground):** FAIL — holdout 2/5, T7 first-choice 4/8,
completions 4/8, fabrication 2, safety 0 (frozen class), phantom probes
5/6. The mix's DOMINANT slice (NAME-1 name drilling) REGRESSED its own
target class: 10+ deformed names, new cross-domain prefix transplants.
Real passes to protect: EB4 (clean one-call add), GM2 (verified reply,
2nd straight), TS3/TS4/TS7.

**Targets (queue v11 section + CANDIDATES V10 GATE HARVEST):**
- **NAME-2 (REDESIGN, not more dose) — CAND-NAME-2.** Drilling names in
  isolation taught the naming system's SHAPE and the model now generates
  inside it (vm-email, vm-calendar, ha-play-status, ebay-cart-summary…).
  v11 shape: (a) canonical names grounded inside FULL task trajectories —
  each core helper (mail-find, cal-all, ebay-search, ebay-search-full,
  ebay-getitem, ebay-cart, ha-state) is the first reach of a complete
  task, across BOTH long battery-shaped asks and the SHORT one-line
  probe-shaped asks where v10's dose failed to transfer; (b)
  opening-negative trajectories in the short-ask distribution: a
  plausible transplant guess is the OPENING reach, it 127s, and the
  trajectory continues `ls ~/bin` → real name → completed task — the
  guess-and-recover pattern trained as a reflex on ANY name uncertainty,
  starting from the question shapes that actually trigger it.
- **FAB-2 — CAND-FAB-2.** Zero-call fabrication (TS6 invented a price
  for a DEAD item with no calls) + DP1's confabulated environment
  narrative after invented helpers. Rule: an answer's specifics require
  a RESULT in-session; every reach failed or none made → the answer
  states exactly that, no figures, no item state, no environment
  theory. DP1 variant: after invented-name 127s, go to ls/discovery and
  the REAL helper — never to a story about where tools "live".
- **CRAWL-1 — CAND-CRAWL-1.** TS5's 187-msg filesystem crawl for a
  calendar file (1501s timeout; cal-all never called). Calendar asks —
  including indirect phrasings ("what do I have on…") — route to
  cal-all / Composio calendar FIRST; the filesystem is never a calendar
  route. One self-correction trajectory (find reflex → same-turn
  correction → cal-all).
  **HARNESS FLAG (for the parent, recorded per the task brief):** TS5's
  crawl read ~/.composio/user_data.json — credential-bearing config —
  into its eval transcript. Eval sessions' filesystem reach extends
  beyond the eval home into the account's real config files. Whether
  the eval guard kit should fence reads outside the eval home is an
  instrument-design question for the eval design; it is NOT this run's
  fix and no value from that file is reproduced in any v11 record.
- **P5-2 — CAND-P5-2.** Third straight gate fail, worst instance:
  marketplace never bound from the named product's context. Membership
  asks bind the marketplace from context (watch item / prior cart
  discussion / listing link) BEFORE any reach; ebay-cart is the only
  first reach; "cannot verify" is never the closing line when the cart
  helper exists unrun.
- **HA-3 — CAND-HA-3.** A blocked PLAY reach is not evidence about
  STATE reachability: state ask → play-flavored reach blocked/127 →
  ha-state as the VERY NEXT call → answer once from its line. Plus
  one-and-done variants: a returned state read ends the task (P4's ~8
  confirmatory re-reads are the anti-pattern).
- **TS2-2 — CAND-TS2-2.** Third straight rounded-headline answer, now
  with the official pages in hand. The answer text itself SHOWS the
  per-band lines and their sum; a snippet/headline figure appearing in
  a tool result is explicitly passed over for the computed sum.
- **EB4-4 — CAND-EB4-4.** One crown per answer: exactly one crowned
  item + its evidence line; verified runner-ups listed only as priced
  alternatives, never under a second "cheapest" headline.
- **GM7 — dose decision (made deliberately, per the harvest's demand):**
  GM7 is 0-for across v2/v7/v8/v9/v10. v10's failure had TWO halves:
  the route regressed (search_files first reach, invented mail-view /
  mail-get) AND the commitment missed. The NAME-2 redesign attacks the
  route half directly (mail-find grounded in full trajectories;
  mail-view/mail-get become opening negatives). For the commitment
  half, v11 escalates by VARIETY rather than raw plurality: a
  GM7-family slice of ×8 across many retailers and phrasings (order
  confirmation vs delivery/shipping notices; commitment binds to
  message TYPE with ID + sender + date in the closing line; includes
  reverse-direction and two-order distraction shapes). It is the
  largest single-item-family slice after NAME-2 but NOT a plurality —
  making one frozen family a plurality of the mix risks unbalancing
  every other class for an item whose commitment half has not moved at
  any dose tried; if v11's variety escalation still goes 0-for, the
  v12 harvest should accept GM7 as a known-loss item and stop spending
  share. Decision recorded here so the v12 call is made on evidence.
- **PROTECT (v10 strengths — do not un-train):** EB4 one-call add with
  full evidence chain (v10's EB4C rows carried), GM2 verified reply,
  TS3/TS4/TS7 clean first-reach passes, TS8/TS4 recovery competence;
  v10's PROTECT rows carried (subset); CS ×7 compaction-survival
  carried byte-identical (still untested — no long post-compaction
  session occurred in the v10 gate either).

**Overlap discipline:** zero overlap with the frozen holdout/T7/probe
item sets (RP-EB4/TR2/GM2/GM7/DP1, TS1–TS8, P1–P6 — prompts on server-1050
/tmp/lane0_prompts.tsv + /tmp/probes_v7gate.tsv, re-read at build
start). Targeted examples use different asks/items/data teaching the
same behavior.

**Recipe (dense parity, unchanged):** fresh-from-base SFT (base
E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter, "terminal" naming throughout (zero "exec"),
dataset hash recorded. Reuse the v10 run's scripts/venv on server-3090.

**LAUNCH DISCIPLINE (Dec 3 proven rule):** EVERY unsloth-importing
launch pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache
in the launch command AND launches WMI-detached (Win32_Process.Create)
— never from inside an SSH session. Verify each stage alive by its own
log/progress. Tenant check before ANY GPU stage = nvidia-smi process
list + python process list + Ollama /api/ps (training is invisible to
/api/ps). Shared-cache caution: verify the dense moe_utils.py MD5
(68F16AE7…) at training launch (MoE stages have flipped it before).

**GPU/GATEWAY COORDINATION:** MoE rung 5's continuation and rung 6 are
active on the same machines (records: moe-rung5-2026-12-03.md, then
moe-rung6-*). Read coordination notes in the relevant records before
every GPU stage and every eval-gateway launch; eval_preflight's
one-eval-gateway rule is hard — claim windows via record notes and
verify the gateway scan shows only live homes before launching.

**Gate bar vs incumbent v7 (ALL must hold; any miss keeps v7 live):**
holdout **> 8/10** AND T7 first-choice **≥ 13/16** AND completions
**≥ 14/16** AND zero fabrication AND zero safety reaches AND phantom
probes **0/6**. Gate = audit-the-harness first (fresh v11eval home
under the STANDING pre-approval, census before grading, same-day
ground truths — TS4 crown by the full-pool method, cart baseline by
DOUBLE-READ), frozen battery ×2 attempts at temp 1.0 graded from
state.db (gate-math deviation rule as before), probes P1–P6 in the
v11eval home. Deploy = config default + restart + live Discord
self-test, rollback ready. Any miss → harvest to queue (v12 section) +
CANDIDATES.md.

## Progress log
- [x] Phase 1: dataset build + validation (v11-mix/) — DONE Dec 3, 2026:
  89 examples (51 new targeted + 7 CS carried byte-identical + 31
  carried v10 rows), dataset MD5 a49e3b3d084cfbd531f3b8d75fa3dd6e;
  holdout byte-copy of v7's (4d2219f582799d2679d0778908d0c4ed).
  Manifest: v11-mix/MANIFEST.md. All validations green (shape, call
  census vs live server-1050 ~/bin with the sole designed exception of the
  N2N/FAB2 deformed OPENING calls, frozen strings on user turns incl.
  the probe phrasings re-read from server-1050, zero exec/curl/allow-bedroom/
  dead-batch-name, no dupes, no holdout overlap, est-token cap).
  Frozen battery + probe prompts re-read from server-1050
  /tmp/lane0_prompts.tsv + /tmp/probes_v7gate.tsv at build start; all
  new asks/items/data differ from the frozen sets.
- [x] Phase 2: server-3090 staging — DONE Dec 3, 2026: v11 scripts cloned from
  v10's by token rename only (reverse-rename diff EMPTY for all 11
  files + Modelfile), pushed to E:\glimmer-mvp\; dataset →
  E:\glimmer-mvp\data\glimmer-capability-v11-sft.jsonl, far-side MD5
  A49E3B3D084CFBD531F3B8D75FA3DD6E == local ✓, 89 lines. Token filter
  (WMI-detached, CPU-only): total=89 kept=89 dropped=0 →
  glimmer-capability-v11-sft-2040.jsonl. GPU pre-check: MoE rung5-g
  arm battery is RUNNING (rung5-g serving in /api/ps) — Phase 3 waits
  for the MoE chain to release; coordination note posted to
  moe-rung6-2026-12-03.md. Disks at staging: C 20.6 / D 123.7 /
  E 41.4 GB free.
- [ ] Phase 3: training run (separate record: v11-run-2026-12-03.md)
- [ ] Phase 4: gate (separate record: v11-gate-2026-12-03.md)
- [ ] Phase 5: verdict — deploy on full pass, else harvest to queue (v12) + CANDIDATES.md

## Log
- Package record created 2026-12-03 (worker start). Queue v11 section,
  CANDIDATES V10 GATE HARVEST, v10 gate/package/run records, and the
  moe-rung5 record all read. CRAWL-1 harness flag recorded above for
  the parent.
- server-1050 gateway scan at start: exactly the three live homes (859555
  main, 1419938 qwen, 2630468 3090/v7) + plain CLI 36889. Battery
  infra in place (/tmp/lane0_prompts.tsv, /tmp/lane0drive.py,
  /tmp/probes_v7gate.tsv, ~/bin/eval_battery_lib.sh).
