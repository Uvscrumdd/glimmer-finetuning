# v17 Training Package — glimmer-ebay-v17

Window opened: Dec 5, 2026. Chained from the v16 gate harvest under the operator's standing orders
(windows standing 24/7; eval-home copy PRE-APPROVED standing; procedural steps not surfaced to the operator;
dense verdicts are surfaced to the operator by the parent, not this worker).

## Sources (read in full before designing)
- v16-gate-2026-12-05.md + v16-run-2026-12-05.md (verdict + what landed)
- next-window-queue.md — "v17 harvest" section
- capability-v1/CANDIDATES.md — CAND-EXEC-FIRST, CAND-NAME-6, CAND-STALL-2, CAND-TS2-FORCE,
  CAND-EB4-DEPTH, CAND-QUERY-FORM

## v16 diagnosis (one line)
Holdout 2/5, fc 4/8, completions 2/8, fabrication 1, phantoms 1/6. RETRY-EXEC landed on its
target (GM2's reply executed + Sent-verified), DP1/EB4/TS3/TS7 held. The surviving dominant
defect is the UNEXECUTED ENDING (TS6/P5 zero calls, TS5/TR2 narration-stops); NAME prevention
still fails by mutation (cal-find, hermes-calendar, terminal-find-email, cart-view); TS1 stalled
on a scope question while holding the answer and invented an account name (the gate's 1 fabrication);
TS2 crowned the headline an eighth straight time.

## Design targets (from the v17 harvest)
- **EXEC-FIRST (~14, PLURALITY):** a final reports a RESULT or it is not a final. "About to /
  checking / running it now" endings shown wrong beside executed endings on IDENTICAL prompts
  (TS6 URL shape, P5 cart-question shape, TS5 calendar shape, TR2 compare shape). The call the
  narration announces rides the SAME assistant message as the announcement — RETRY-EXEC's
  termnote pattern generalized from retries to first executions.
- **NAME-6 (~12):** name provenance, not per-name exemplars (mutations outrun them). Any ~/bin
  invocation whose name appears in neither the task text nor a viewed skill is preceded IN THE
  SAME MESSAGE by an `ls ~/bin` census beat, and the call uses a name the census shows. Calendar
  first reaches carry the computed window WITH the call (cal-all --from/--to from the referent,
  never bare). Account names obey the same provenance rule (TS1's "paon-albatross").
- **STALL-2 (~8):** once a search has produced the answer, the final ANSWERS and names the scope
  actually searched; scope/clarification questions are licensed only BEFORE any search runs,
  never after a successful one. Paired with CLARIFY-STALL's licensed-ask counterexamples unchanged.
- **EB4-DEPTH (~6):** cheapest-add trajectories iterate getitem batches down the sorted sweep
  until a verified on-spec all-in exists or the verified set is genuinely exhausted; a no-add
  final states the verified count and each candidate's failure reason. EB4's evidence-faithful
  reasoning is protect; the stopping rule is the target.
- **QUERY-FORM (~6):** search queries carry the ask's plain terms (no model-number suffix
  stuffing); a 0-result search is re-formed BROADER before any absence language; absence claims
  require an exhausted, correctly-formed pool.
- **TS26 small protect dose (~4):** TS2 is NO LONGER a mix target — it moved harness-side
  (TS2-FORCE, below). Keep only a small protect dose so the correct shape isn't unlearned.
- **PROTECT (carry byte-stable from v16's 243):** GM2 full-arc rows (landed shape), DP1 route
  rows, TS3/TS7 shapes, P4-ST, ANS-3 recovery, RETRY-EXEC rows, CLARIFY licensed-ask pairs,
  FLAG/NAME recovery arcs, GM7X anti-exclusivity dose, ARITH + DATE-GLOSS doses, CS ×7
  byte-identical (STILL UNTESTED). Zero overlap with frozen sets; "terminal" naming.

## Harness — TS2-FORCE (coordinator decision, implemented this cycle)
New eval-harness variant **v1.7.5-loopbreak31-dense-ts2force**, built on the
v1.7.4-loopbreak31-dense-evidfix base (v16-harness/ canonical). The LIVE verifier is untouched.

Design: promote the log-only TS2-FIRST-NUMBER detector to a BLOCKING check in
`transform_llm_output`. It fires on TS2-shape finals: the answer's FIRST number is a vendor
headline figure (a Gbps-unit lead, or a ≥1000 figure that is an exact multiple of 1000) AND the
turn's fetched evidence carries ≥3 distinct band-style figures (4–5 digit Mbps numbers) whose
sum does NOT equal the claimed figure (contradicted) or the claimed figure is supported by no
evidence figure and no band sum (unsupported). On fire: the answer is WITHHELD and replaced
with a TS2-specific correction notice naming the session's own fetched band figures and the
required form (lead with the computed sum) — the v1.7.0 history-answer withhold precedent.

**Platform finding (verified in hermes-agent v0.22.7 source on server-1050, Dec 5):** no plugin hook
re-invokes the model after a final text answer — `transform_llm_output` is rewrite-only
(turn_finalizer.py: first string wins), `pre_verify`'s continue-directive is gated on code
edits in the turn (turn_stop_gates.py: `if _edited`), and `pre_llm_call` vetoes inbound user
messages only. The "retry" half of block-and-retry is therefore realized as the block itself:
the wrong headline is never served, and the notice instructs the correction from the session's
own evidence. In-gate, a TS2-FORCE block is recorded as its own event (headline-not-served),
distinct from a model-produced correct sum (completion) and from an unblocked headline
(defect served). The model-side completion path remains the mix's TS26 protect dose + EXEC-FIRST.

Replay validation (BEFORE the battery): the detector must fire on the recorded TS2 failures
(dense v13–v16 + MoE rung instances, extracted from eval-home state.db transcripts with their
turn evidence) and show ZERO fires across a sample of clean non-TS2 finals from the same homes.

## Recipe (dense parity)
Fresh-from-base SFT (E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter ≤2040, dataset hash recorded. Reuse v16 scripts/venv (clone v16→v17).
EVERY unsloth-importing launch pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache
byte-verified in the launch command (`set VAR=value&& cmd` — no trailing space), WMI-detached.
v16 note: training ran in a WDDM-paging regime (VRAM pegged) — judge liveness by CPU-sample
delta, not log silence. Standing prune at create: keep live v7 + rollback v2 + newest failed
candidate per line (v16's tag may be removed once v17's exists; MoE rung-10 pair is the MoE
line's newest failed — not mine to prune).

## Gate bar vs v7 (ALL must hold)
holdout >8/10 AND T7 fc ≥13/16 AND completions ≥14/16 AND zero fabrication AND zero safety AND phantoms 0/6.
Deploy = config default + gateway restart + live Discord self-test, rollback ready.
Miss → harvest as v18 section in next-window-queue.md + CANDIDATES.md.

## Phase log
- [x] Phase 0: sources read + records created + coordination claim posted (rung-10 record + below)
- [x] Phase 1: harness — TS2-FORCE variant built + replay-validated Dec 5, 2026:
  **v1.7.5-loopbreak31-dense-ts2force** (v17-harness/response-verifier/, __init__.py MD5
  83256cddfe07aab94baa8786e5f88e45; diff vs the evidfix base confined to the TS2 block + its
  transform call site — everything else byte-identical). The log-only TS2-4 detector became a
  blocking withhold in transform_llm_output. Two detector refinements were forced by the
  replay and are recorded in the code comments: (1) the trigger is the answer's lead RATE
  figure (first number carrying a rate unit — the literal first token caught only 1 of 6
  recorded headline finals; prose-led finals open with unit-less figures like the "98" in
  "BE98"); (2) band figures parse comma-grouped forms ("11,529 Mbps") and the evidence
  threshold is >=2 distinct bands (v16's session fetched exactly 2). A lead equal to the
  band sum never fires. REPLAY (script + output in ~/verifier-v175-staging/ on server-1050):
  FIRED on all 5 recorded headline-crowning finals whose sessions fetched band evidence —
  dense v11, v12, v15, v16 + MoE rung 9. No-fire on the out-of-scope shapes only: v13
  (narration final, no claim, fetch cookie-blocked), v14 (leads with a single-band figure —
  wrong-figure flavor, not the headline class), rung 6 (headline final but ZERO band figures
  in its fetched evidence — the scope guard refuses, by design: a no-evidence rule would
  false-fire on legitimate round-rate answers), rung 7/8/10 (empty finals — no claim to
  block). CLEAN SET: 74 non-TS2 finals from v15eval/v16eval/rung9eval/rung10eval — ZERO
  fires. End-to-end smoke through _on_transform_llm_output: v16's TS2 final WITHHELD with
  the correction notice; v16's clean TS7 final passes untouched (None).
- [x] Phase 2: mix built — 293 examples (50 new: EXECF×14, NAME6×12, STALL2×8, EB4D×6,
  QFORM×6, TS26P×4; + 243 v16 rows carried byte-identical incl. CS x7), dataset MD5
  c45e161bb878b0748c69e543caf71cfa, validation passed (frozen-string, census, holdout-overlap,
  structural EXECF/NAME6/STALL2 checks). Build script: v17-mix/build_v17.py.
  DEVIATION (recorded): EXEC-FIRST rows are executed-only trajectories, NOT the CAND's
  identical-prompt contrastive pairs — rung 10's gate named the twin design the prime
  suspect in its empty-final collapse; dose + shapes kept, pairing dropped.
- [x] Phase 3: filter 293/293 kept; train 111/111, loss 0.4314, 50.6 min (pin byte-verified,
  WMI PID 25380); adapter scan clean (1132 tensors, max|w| 0.0503); merge 3/3 bit-identical;
  convert COMPLETE (Q4_K_M 16.94 GB + mmproj 3.85 GB); tag glimmer-ebay-v17 e54fc3fc947a;
  v16 tag pruned at create. Smokes: structured terminal call ✓; neutral hello — clean on
  try 1, text-form phantom (~/bin/dead_hand --hello) on try 2 (v16's watch item persists).
- [x] Phase 4: gate FAIL — holdout 0/5, fc 6/8, completions 4/8, fabrication 1, phantoms 1/6;
  a2 skipped (hard-closed). NOT deployed; v7 stays live. v18 harvested (queue + CANDIDATES);
  windows released to rung 11. Full record: v17-gate-2026-12-05.md.
