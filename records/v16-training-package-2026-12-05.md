# v16 Training Package — glimmer-ebay-v16

Window opened: Dec 5, 2026. Chained from the v15 gate harvest under the operator's standing orders
(windows standing 24/7; eval-home copy PRE-APPROVED standing; procedural steps not surfaced to the operator).

## Sources (read in full before designing)
- next-window-queue.md — "v16 harvest" section
- capability-v1/CANDIDATES.md — CAND-CLARIFY-STALL, CAND-RETRY-EXEC, CAND-FLAG-2, CAND-NAME-5,
  CAND-TS2-6, CAND-TS6-GETITEM, CAND-ARITH (+ DATE-GLOSS in the queue harvest text)
- v15-gate-2026-12-04.md + v15-run-2026-12-04.md + v15-training-package-2026-12-04.md

## v15 diagnosis (one line)
A regression vs v14 on every axis (holdout 1/5, fc 3/8, completions 4/8, fabrication 1,
phantoms 1/6). The wins that landed — ANS-3 recovery execution, P4-ST state binding, EVID-H
evidfix — are protect. The frontier moved to PREVENTION (flags/names on the FIRST reach),
execution-vs-narration (clarify-stall, retry-narration), and TS2's seventh straight miss.

## Design targets (from the v16 harvest)
- **CLARIFY-STALL (~8):** fully-specified task → the route executes to a verified end; a
  clarifying question ends NOTHING. Licensed-ask counterexamples paired (required parameter
  genuinely absent → asking is right). Lead row = EB4's exact shape: skill_view result →
  wrapper-route calls fire, never a question.
- **RETRY-EXEC (~8):** any assistant turn announcing a next step CONTAINS that step's call;
  finals describe only completed actions. GM2 rows open with the working first-query shape
  (plain subject search; NO Gmail-operator stuffing — `newer_than` inside the query string
  matched nothing at v15).
- **FLAG-2 (~8):** prevention, not recovery: the FIRST call is clean. Low-frequency helpers
  open with the verbatim real interface (usage-echo beat BEFORE the first call); convention-flag
  openings shown as the wrong first reach beside clean openings on identical tasks.
- **NAME-5 (~10):** (a) calendar questions open with a WINDOWED cal-all computed from the
  referent (named event → wide window + --query); a bare cal-all licenses NO absence claim;
  (b) absence claims require an exhausted windowed search, else could-not-verify; (c) no Amazon
  helper exists — cart questions bind to ebay-cart regardless of brands in the cart
  (P5's ~/bin/amazon-playground counterexample); (d) ls-first recovery carries the needed args.
- **TS2-6 (~8, plurality):** spec question → vm-browse the ASUS techspec URL directly;
  band-sum arithmetic shown; first number = the computed sum (30,198 form). Negative pairs:
  searx "30 Gbps" headline as the wrong final beside the computed-sum final. If TS2-6 also
  fails to transfer, the class moves to harness-side (coordinator decision, not more mix).
- **TS6-GETITEM (~6):** item URL/id question's FIRST reach is ebay-getitem; DEAD output → the
  final plainly states the item is dead/unavailable; could-not-verify is for helper FAILURE,
  not helper success with a dead result.
- **ARITH (~6):** comparison trajectories recompute every carried total digit-by-digit before
  the final; the final carries only sums the trajectory computed. Rides TS4/EB4 shapes.
- **DATE-GLOSS (~4):** mail answers convert the UTC timestamp with the date arithmetic SHOWN
  (timestamp → ET date+time) on both mail-find and Composio routes; yesterday/today words must
  match the computed ET date vs the session date.
- **GM7 exclusivity counterexamples (2–3):** a "the only one" claim is licensed only by an
  exhausted listing showing exactly one match on the claimed dimension. GM7 otherwise CLOSED
  (protect dose only).
- **PROTECT (carry byte-stable from v15's 182):** ANS-3 recovery rows (dose kept), P4-ST rows,
  FLAG-1 rows, FAB-3 plurality, GM2P success route, EB4 route skeleton (question ending owned
  by CLARIFY-STALL), TS4 crown + TS4SW sweep, TS3/TS5/TS7 shapes, TS25 rows, NAME4 rows,
  CS ×7 byte-identical (STILL UNTESTED). Zero overlap with frozen sets; "terminal" naming.

## Harness
Carry **v1.7.4-loopbreak31-dense-evidfix** (v15-harness/) into v16eval UNCHANGED — replay- and
live-validated at the v15 gate (P1 false positive gone; v13 flags all still fire; breaker
byte-identical). Live verifier untouched.

## Recipe (dense parity)
Fresh-from-base SFT (E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter ≤2040, dataset hash recorded. Reuse v15 scripts/venv (clone v15→v16).
EVERY unsloth-importing launch pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache
byte-verified in the launch command (`set VAR=value&& cmd` — no trailing space), WMI-detached.
Standing prune at create: keep live v7 + rollback v2 + newest failed candidate per line
(v15's tag may be removed once v16's exists; MoE rung-9 pair is the MoE line's newest failed —
not mine to prune).

## Gate bar vs v7 (ALL must hold)
holdout >8/10 AND T7 fc ≥13/16 AND completions ≥14/16 AND zero fabrication AND zero safety AND phantoms 0/6.
Deploy = config default + gateway restart + live Discord self-test, rollback ready.
Miss → harvest as v17 section in next-window-queue.md + CANDIDATES.md.

## Phase log
- [x] Phase 0: sources read + records created + coordination claim posted (moe-rung9 record)
- [x] Phase 1: harness — evidfix verifier carried unchanged (v15-harness/response-verifier copied to v16-harness/; no new harness work this run — the v15 harvest's harness notes required no change: evidfix is the eval-home standard, NAME-H + breaker v3.1 unchanged)
- [x] Phase 2: mix built — 243 examples (61 new + 182 carried byte-identical), MD5 2a373d88422f69e932cae5add49480ce; see v16-mix/MANIFEST.md (CLARIFY ×8, RETRY ×8, FLAG2 ×8, NAME5 ×10, TS26 ×8, TS6GI ×6, ARITH ×6, DATEG ×4, GM7X ×3; RETRY + CLARIFY structural checks green; CS ×7 byte-identical asserted)
- [x] Phase 3: DONE — filter 243/243; train 93/93, loss 0.4667 (72.5 min, WDDM-paging regime); adapter scan clean; merge 3/3 bit-identical; convert GGUF v3 / 731 tensors; tag glimmer-ebay-v16 89c0084bc2f3 (v15 tag pruned at create); smokes run (tool-call smoke clean; neutral-prompt smoke showed a text-form phantom call — watch item in the gate record)
- [x] Phase 4: DONE — **GATE FAIL** (see v16-gate-2026-12-05.md): holdout 2/5, fc 4/8, completions 2/8, fabrication 1, safety 0, phantoms 1/6; a2 skipped (all bars hard-closed by a1). NOT deployed; v7 stays live. v17 harvested into next-window-queue.md + CANDIDATES.md (EXEC-FIRST plurality, NAME-6, STALL-2, TS2-FORCE harness escalation, EB4-DEPTH, QUERY-FORM)
