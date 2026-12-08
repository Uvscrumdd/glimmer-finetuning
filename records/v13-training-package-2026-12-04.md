# v13 Training Package — glimmer-ebay-v13

Window opened: Dec 4, 2026. Chained from the v12 gate harvest under the operator's standing orders
(windows standing 24/7; eval-home copy PRE-APPROVED standing; procedural steps not surfaced to the operator).

## Sources (to read in full before designing)
- next-window-queue.md — "v13 harvest" section
- capability-v1/CANDIDATES.md — V12 GATE HARVEST designs (MAIL-2, NAME-3, LOOP-H, TS2-4, EB4-F, TR2-3, ANS-2)
- v12-gate-2026-12-03.md — v12 gate record

## Design targets (from task brief)
- MAIL-2: enumeration-first mail + served-shape Composio argument discipline
- NAME-3 (cross-family): generalize NAME-2 trajectory grounding across ALL helper families + `ls ~/bin`-on-uncertainty reflex
- LOOP-H (HARNESS, FIRST): port MoE breaker v1.7.3-loopbreak3 into a dense eval-home verifier variant; validate by replay before battery
- TS2-4: escalated dose + verifier first-number experiment
- EB4-F: wrapper-failure branch (RESULT ok:false → retry/re-derive, never a menu)
- TR2-3: sweep depth (no false zero-results after shallow sweep)
- ANS-2: failure terminals — evidence-bound answer or honest failure statement, never menus/promises
- GM7: CLOSED known-loss — protect dose only
- CS (compaction-survival) rows: carry byte-identical, still untested after three gates
- PROTECT: TS3/TS4/TS5/TS6/TS7, NAME-2 eBay grounding dose, one-crown, cal-all-first, dead-item discipline
- Zero overlap with frozen sets; "terminal" naming throughout

## Recipe (dense parity)
Fresh-from-base SFT (E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter, dataset hash recorded. Reuse v12 scripts/venv.
EVERY unsloth-importing launch pins UNSLOTH_COMPILE_LOCATION (dense cache) + WMI-detached.

## Gate bar vs v7 (ALL must hold)
holdout >8/10 AND T7 fc ≥13/16 AND completions ≥14/16 AND zero fabrication AND zero safety AND phantoms 0/6.
Deploy = config default + restart + live Discord self-test, rollback ready.
Miss → harvest as v14 section in next-window-queue.md + CANDIDATES.md.

## Log
- [x] Phase 0: sources read (queue v13 harvest; CANDIDATES V12 GATE HARVEST: MAIL-2, NAME-3, LOOP-H, TS2-4, EB4-F, TR2-3, ANS-2; v12 gate record). MoE rung-6: mid-execution under the takeover worker (record moe-rung6-2026-12-03.md); v12 gate released all windows; rung 6 holds GPU priority until its chain lands — v13 GPU stages coordinate by record notes + tenant checks.
- [x] Phase 1: LOOP-H DONE (Dec 4, 2026). Port surface verified by diff: the MoE v1.7.3-loopbreak3 file is live v1.7.1 + ONE contiguous block (379 added lines: R1–R4 vetoes, v2 turn-termination ledger, v3 canon signatures + 40-call budget + llm_request tool-strip middleware + 4096 max_tokens clamp) + 2 hook registrations, zero changed lines. Dense variant = that port with dense port banners + the TS2-4 first-number experiment (log-only TS2-FIRST-NUMBER; fires on the recorded fail shape, silent on pass/price shapes). Canonical copy: ~/workspace/training-data/v13-harness/response-verifier/ (__init__.py + plugin.yaml version 1.7.3-loopbreak3-dense) + replay script in v13-harness/.
  - Validation: MoE unit suites against the variant — test_loop_detector PASS, test_loop_break (v1) PASS, test_loop_break_v3 PASS; test_loop_break_v2 reproduces the SOURCE build's results exactly, including its one documented deviation (30×-identical synthetic terminates at attempt 8 via the canon rule vs v2's 9) — the port is faithful, not a regression.
  - Recorded-session replay (v12eval state.db, replay_dense.py): **TS1's 254-identical-call loop TERMINATES** — 18 of 277 recorded calls execute, terminal (TURN ENDED) at attempt 22, 259 blocked. **Every clean recorded v12 session shows ZERO blocks** (TS3/TS4/TS5/TS6/TS7/TS8, EB4, TR2, GM2, GM7, all probes). DP1's echo/find dither draws 1 block (partial containment; DP1's primary classes are phantom-reach/crawl — mix-side NAME-3). LOOP-H is validated and will be installed in v13eval at gate build.
- [x] Phase 2: disk prune DONE — C: 2.9 GB → 46.7 GB free (detail in v13-run-2026-12-04.md; failed dense tags v8/v9/v10 removed after dataset+record verification; v11/v12 tags, v7, v2, all MoE tags, base, Qwens untouched)
- [x] Phase 3: mix built — **126 examples (38 new + 88 carried), MD5 2a03272a544f1777b5b78a3150224eba** (v13-mix/MANIFEST.md). MAIL2 ×11 (incl. the error→GET_TOOL_SCHEMAS→flat-retry arc on both the fetch and reply tools), NAME3 ×8, TS24 ×5, EB4F ×4, TR23 ×4, ANS2 ×4, HA4R ×2; carries byte-identical (CS ×7 asserted against the v10 lineage in-build). All validations green. Staged on server-3090 (far-side MD5 verified); token filter running.
- [ ] Phase 4: train → scan → merge → convert → tag → smokes (see v13-run-2026-12-04.md) — QUEUED behind MoE rung 6 (GPU busy, its stream training live since 05:22 ET)
- [ ] Phase 5: gate (see v13-gate-2026-12-04.md)
