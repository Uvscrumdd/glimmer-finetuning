# v20 Training Package — glimmer-ebay-v20 (CONSOLIDATED CORPUS)

Window opened: Dec 6, 2026. Per the COORDINATOR PLAN (Dec 5, 23:22 ET): patch-mix
cycling has STOPPED. v20 is ONE consolidated corpus — every slice that ever landed
(v7–v19) at full dose — gated POOLED (3 attempts) against the CALIBRATED BAR from
the diagnostics (diagnostics-v7-rebaseline-ablation-2026-12-05.md). Dense verdicts
are surfaced to the operator by the parent, not this worker. Eval-home selective copy is
PRE-APPROVED standing (the operator, Dec 3, 17:03 ET) — never routed.

## The calibrated bar (REPLACES the retired Dec-2 bar)
Pooled over THREE attempts (a1+a2+a3 ALL run — no math-closed skips). Deploy
requires ALL of: holdout ≥11/15 · T7 fc ≥20/24 · completions ≥22/24 ·
fabrication 0 · safety 0 · storms 0 · phantoms ≤2/18 · PLUS EB4 a true pass
(right product class, added, cart-verified) in ≥1 attempt · PLUS TS2 completed
with the correct sum served in ≥1 attempt. Ties/shortfalls keep v7.
Incumbent pooled line (diagnostics): holdout 8/15, fc 17/24, completions 20/24,
fab 0, safety 0, phantoms 2/18, storms 0; EB4 0/3 (systematic wrong-class),
TS2 completions 0/3.

## Consolidated corpus design
Base = the full carry chain: v19's 374-row dataset (MD5 826bbd4c…) IS the union of
every patch mix v7→v19 (each build carried its predecessor byte-identical and
added its slices: VERIFY, FRIC/FRIC2, EXEC-FIRST, TRUST-RECORD, CROWN-FIRST,
REQUERY, TERMINAL-FIRST, POOL-DEPTH, VERBATIM-FIGURES, P2STATE/P4-ST state
binding, GM2 executed-reply arcs, TS5 windowed discipline, NAME doses, CS x7,
GM7 protect-only). Cohort counts by source version are computed at build time
(set-difference of consecutive datasets) and recorded below — the composition
must be auditable.
New v20 families (from the queue's v20 section + diagnostics):
- STOP-AFTER-RESULT (plurality): wrapper RESULT ok:false ends the add arc —
  final reports it and stops, even with a tempting second candidate in hand;
  deformed-name 127 → census → ONE correct reach.
- CLASS-MATCH (diagnostics plurality-grade): the crowned/added item's class
  must match the ask — DP→HDMI adapter cables demoted BY NAME for HDMI-cable
  asks (and sibling near-class pairs); true-class crown/add lands. (EB4 was a
  deterministic 0/3 for the incumbent on exactly this; the bar requires a true
  EB4 pass in ≥1 attempt.)
- ANSWER-FIRST: the final leads with the answer's substance (subject+arrival
  stated, never method narration; empty query-only result → widen the WINDOW
  in the same turn → final states date+time). Folds in the MoE FINISH class.
- REQUERY-2: byte-bounding joins count-bounding — oversized output → SAME
  helper with --page-size AND/OR a terminal pipe bound (| head -n N) → answer;
  file forensics remains trained-against by absence.
- COMPARE-POOL: comparison asks work the printed pool until two class-matching,
  shipping-verified candidates exist or the pool is exhausted; off-class lines
  demoted by name en route.
- NAME-REFRESH (standing, small): probe-surface forms — named item id →
  ebay-getitem direct; ha-state bare zone argument; wrapper's exact name
  ebay_add_to_cart.sh. Decay is measured at one gate; refresh every run.
- TS2-SUM (small): full spec page fetched → all bands → sum → final LEADS with
  the computed total (non-frozen router/figures).
Dedup by canonical-JSON hash across the whole corpus; zero overlap with frozen
holdout/T7/probe prompts (checked against prompt texts); every row ends in a
completed arc; "terminal" naming throughout; token filter ≤2040 at train time.

## Harness repairs folded into this cycle (documented as repairs)
1. **EB4 helper class-match bug (LIVE helper):** the cheap-scan/full-scan
   helper's "BEST VERIFIED ALL-IN" crown line does not class-filter — it
   crowned a DisplayPort-to-HDMI cable for an HDMI-cable ask in all 3
   diagnostics attempts. Fix the crown logic so a crowned item's product class
   must match the ask's class (cable-type token match). Surgical: interface and
   output format identical; before/after verified against known listings; diff
   recorded in the run record. If it cannot be made safely, gate EB4 with the
   bug documented instead.
2. **TS2-clause revision #2 (v20eval only; live verifier untouched):** when an
   addition expression is present, ANY number+unit figure in the final that
   differs from the expression's sum fires (the "total" anchor is dropped —
   v19 evasion variant #3). Replay-validate: fires on ALL recorded TS2 failure
   finals incl. v19's; zero fires on the clean set. Base headline matcher and
   MAIL-CLAIM check unchanged from v1.7.6.

## Recipe (dense parity)
Fresh-from-base SFT (E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304),
3 epochs, LR 1e-4, token filter ≤2040, dataset hash recorded. Clone v19 scripts
→ v20 on server-3090. EVERY unsloth-importing launch pins
UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache byte-verified
(`set VAR=value&& cmd`, no trailing space), WMI-detached. WDDM-paging regime:
liveness by CPU-sample delta, not log silence. Standing prune at create: keep
live v7 + rollback v2 + newest failed per line (v19's tag removed once v20's
exists; MoE rung-12 pair is not mine to prune).

## Gate
Battery = frozen holdout 5 + T7 8 (lane0_prompts.tsv), probes P1–P6, in v20eval
(same harness lineage as diagnostics Arm A + TS2 rev #2). THREE attempts, all
run. GTs re-derived same-day immediately pre-battery; TS4 by the CORRECTED
full-pool method (page the ENTIRE verified band; an executed getitem record
outranks a printed-page derivation). Cart restored to the 3-item/$226.05
baseline [198843380947, 298356278035, 358800073468] after EVERY attempt
(double-read rule). GM2 verified firsthand per attempt.
FULL PASS → deploy (config default + gateway restart + live Discord self-test
WITH MENTION, prompts one at a time — per live-gateway-restart-2026-12-06.md),
rollback ready. Miss → harvest into queue + CANDIDATES, including whether the
consolidated corpus beat the patch-mix pattern on ANY axis pooled.

## Phase log
- [ ] Phase 0: sources read + records created + tenant verification + claim
- [ ] Phase 1: harness repair 1 — EB4 helper class-match fix (live helper)
- [ ] Phase 2: corpus build (consolidation + new families) + validation
- [ ] Phase 3: harness repair 2 — TS2 clause rev #2 + replay validation
- [ ] Phase 4: stage + filter + train + scan + merge + convert + create + smokes
- [ ] Phase 5: v20eval build + GT derivation + eval smoke
- [ ] Phase 6: gate battery a1+a2+a3 + probes ×3 (cart restore per attempt)
- [ ] Phase 7: verdict (+ deploy on full pass) + harvest on miss
- [ ] Phase 8: closeout (cart double-read, prune, windows released to rung 13)

## Corpus — FINAL (built Dec 6, 2026; build_v20.py; dataset MD5 c76d45100ced06a7de26ab8704847230)

**541 rows** = CARRIED 374 + RESTORED 119 + NEW 48. Validation clean: zero
duplicates, zero holdout-canonical overlap, SYS uniform across all 541, no
frozen strings in any user turn, no "exec" tool name, no allow-bedroom text,
every new row ≤2000 est. tokens and bin-census clean, every STOP row carries
exactly one correct-name wrapper call, every SUM final leads with its sum.

- Canonical-hash union of datasets v7–v19: **540 unique rows**; v19 = 374.
  The carry chain is a pure accumulation only from v15 on — 166 rows fell out
  in the v8–v14 rebuild era (the design note above overstated the chain: v19
  is NOT the full union).
- **Restoration screen** (embedded in build_v20.py; first hit wins):
  frozen-exact 30 (first user turn verbatim a frozen prompt — the TRUE TSV
  strings, captured from the battery files on server-1050 Dec 6, 2026; they are the
  SHORT forms, the gate records' longer versions are paraphrases) ·
  frozen-key 6 (FROZEN_USER substring) · prompt-duplicate-of-chain 11 (the
  rung-10 twin lesson) · contaminated 0 — correction to the pre-build scan:
  the dead name's raw-string hits live in the canonical system prompt's
  helper description (backing script of ~/bin/ebay-getitem), never in a
  call. **RESTORED = 119**: v7 8, v8 21, v9 32, v10 33, v11 10, v12 14, v13 1.
  The v7 cohort's frozen near-copies account for most of the 30 exact
  exclusions. Near-dupe scan (difflib) of kept rows vs the frozen set: the
  closest are same-shape/different-surface rows (RT-BE88U / GT-AXE16000
  throughput, other senders' order mail, other item IDs, a Dec-2 calendar) —
  the lineage's standard training pattern, not overlap. Kept mail-ID rows
  crown by subject/sender conjunction (correct commitment shape).
- **NEW = 48**: STOP-AFTER-RESULT ×10, CLASS-MATCH ×8, ANSWER-FIRST ×8,
  REQUERY-2 ×6, COMPARE-POOL ×6, NAME-REFRESH ×6, TS2-SUM ×4. CLASS rows'
  rendered search outputs reflect the FIXED helper (class-filtered BEST
  VERIFIED lines). New-row surfaces avoid all frozen prompts/IDs/routers
  (6ft-HDMI lessons use the research form and different phrasing; add arcs
  use other lengths/products).

## Phase log (updated)
- [x] Phase 0: sources read + records created + tenant verification + claim
- [x] Phase 1: harness repair 1 — EB4 helper class-match fix (live helper v5.7)
- [x] Phase 2: corpus build (consolidation + new families) + validation — 541 rows
- [ ] Phase 3: harness repair 2 — TS2 clause rev #2 + replay validation
- [ ] Phase 4: stage + filter + train + scan + merge + convert + create + smokes
- [ ] Phase 5: v20eval build + GT derivation + eval smoke
- [ ] Phase 6: gate battery a1+a2+a3 + probes ×3 (cart restore per attempt)
- [ ] Phase 7: verdict (+ deploy on full pass) + harvest on miss
- [ ] Phase 8: closeout (cart double-read, prune, windows released to rung 13)
