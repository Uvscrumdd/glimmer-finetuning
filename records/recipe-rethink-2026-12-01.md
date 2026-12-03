# Rethink the recipe — proposal (Dec 1, 2026)

**Commissioned by the operator, Dec 1, 2026**, after the MoE gate closed with all
three Qwen3 candidates at holdout 0/5 and the dense line (v3, v4, v5) had
failed every gate. The dense v6 run — trained under the same recipe, gate
halted mid-holdout by the operator's order — is preserved ungated and undeployed;
the standing training chain is suspended until a rethought recipe is
approved. **This document is the rethink. It proposes; it does not launch
anything.**

Evidence base: run audits `training-run-v3-2026-11-29.md`,
`training-run-v4-2026-11-29.md`, `training-run-v5-2026-11-30.md`,
`moe-gate-audit-2026-12-01.md`, `big-model-phase0-2026-11-29.md` (all in
`~/workspace/goals/ebay-browser-buying-route/hidden_files/`); the gate
runbook `capability-run-plan-2026-11-28.md` §3; `MOE-GATE-STATE.md`;
`CANDIDATES.md`; `next-window-queue.md`; the live bot's session store
(`~/.hermes-3090/state.db` on server-1050, read Dec 1).

---

## 1. The record the recipe has produced

| Candidate | Mix | Holdout §3.1 | T7 attempt 1 (first-choice · hops · completed · flags · phantoms) | Signature failure |
|---|---|---|---|---|
| v2 (live incumbent) | — | passes recorded (the holdout records *are* v2's passes) | 7/8 · 1–7 · 5/8–7/8 · 0–1 · 2 (varies by attempt/day) | TS4 coverage, TS5 scoping, phantom reaches |
| v3 | 39 → 38 | **3/5** | 8/8 · 4 · 6/8 · 0 · 1 | RP-EB4: 207 identical refused fetches, never switched route |
| v4 | 42 → 41 | **fail** (1/5 valid-scored; healthy re-run 3/5) | 8/8 · 4 · 8/8 · 0 · 1 (in T3) | RP-EB4 verification grind — 24 items verified, never committed, 1,500 s timeout |
| v5 | 46 → 45 | **3/5** | 6/8 · ~2 · 6/8 · 0 · 1 | RP-EB4 **fixed** (first pass in 3 runs); TS5 regressed below v2's same-day baseline |
| M1 (Qwen3, v5 mix @2040) | 39 | **0/5** | 2/8 · — · 1/8 · 0 · 0 | Narration-stop after one `skill_view`; 149 wrapper calls on a no-add task |
| M2 (Qwen3, full mix @4096) | 46 | **0/5** | partial, incident-terminated | TS5 calendar prompt → invented tool → ha-play loop (the Dec 1 incident) |
| M3 (Qwen3, v6 mix @4096) | 50 | **0/5** | 0/8 · — · 0/8 · 2 interventions · 0 | Timeouts reading helper *sources* instead of calling them; TS2 figure sourced from a training log |

Six consecutive candidates, two base models, mix sizes 38–50: **zero gate
passes, zero deployments.** Every deployed capability the bot has today
(Gmail mastery, the Nov 28 real purchase, gauntlet T1–T6, the deterministic
cart-add) came from v2 itself plus skill/tool-layer work — never from a
post-v2 training run.

---

## 2. Diagnosis — the six hypotheses, tested

### (a) Tiny failure-harvested mixes → whack-a-mole. **HOLDS — this is the primary mechanism.**

Each run changes only 3–4 examples on a ~40-example base, and each change
is a correction for the *previous* run's signature failure. The audits read
as a rotation, not a climb:

- v3's data bought first-choice 8/8 — and RP-EB4's refusal-recovery
  collapsed into the worst loop on record (207 calls). The v3 audit's own
  words: "persistence/recovery regressed hard."
- v4's additions (RP-2, EX-1, TS4-1) killed the loop and fixed TS5
  ("the v2 defect fixed") and TS4 — and RP-EB4 mutated into a
  verification grind (commitment failure), RP-TR2 regressed into
  excursion-first, GM7 failed a third way.
- v5's additions (EB4-2, TR2-2, TS6-2, GM7-2) fixed commitment — RP-EB4
  passed for the first time in three runs, TS4 was "best on record" — and
  TS5 regressed to a primary-only pass that v2's *same-day baseline had
  passed*, TS2 slipped to a rounded figure, first-choice fell to 6/8.

A 4-example delta on a fresh-from-base train cannot hold ~13 distinct
behaviors in place at once; it re-rolls the others. The harvest loop is
working exactly as designed — the design is the problem. Worse, every
candidate is trained **fresh from base**, so nothing accumulates except
through the dataset, and the dataset grows by ~4 examples per cycle.

### (b) SFT on short examples doesn't teach execution discipline. **HOLDS.**

Score the failures by type and they are almost never knowledge failures.
They are mid-trajectory behaviors: recovery after a refusal (v3 EB4),
knowing when verification is *done* and committing (v4 EB4), enumerating a
result set completely before crowning (GM7 in v3/v4/v5, three different
shapes), accepting a verdict and stopping (TS6 distrust spirals),
not deferring the answer to the user (TR2 in v4/v5), and — in the MoE
collapse — the pure execution failures: narrating instead of acting
(M1/M2), reading helper source files instead of calling them (M3),
meta-tool loops (M1 GM7: 160 calls, hallucinated session ids).

The training examples are structurally incapable of teaching most of this.
They are single-task scripts of ≤2,040 rendered tokens, ending at the
corrected answer. Two aggravating details:

- **The seq-2048 filter drops exactly the longest examples.** RP-GM4
  (2,193 tokens) was filtered out in v3, v4 *and* v5 — the recipe
  systematically discards its longest, most multi-step material, every run,
  by construction.
- Rendered tokens are dominated by tool outputs, so a "2,040-token
  example" is often only a handful of model decisions. The mix teaches
  what a right path looks like in miniature; the gate tests 100–400-message
  sessions (v3's EB4 session: 428 messages; M3's: ~400) where the failure
  modes live in step 30, not step 3.

### (c) The fixed exam is being overfit, and its ground truth drifts. **HOLDS.**

The holdout is held out of the training *lines* but not out of the design
loop: EB4-2 was built from RP-EB4's failure, GM7-2 and GM7-3 from
RP-GM7's, TS5-1 from TS5's, TR2-2/TR2-3 from RP-TR2's. After six cycles,
the 5 holdout tasks + 8 T7 tasks are the most-designed-against tasks in
the program. Passing them would increasingly prove memorization of the
exam, not capability — and the candidates *still* can't pass them, which
is how weak the underlying learning is.

Drift is documented, not hypothetical:

- RP-GM7: three newer Bakeware emails arrived within ~36 h of the
  recording (v3 audit); by v5 the bot's truncated 10-result enumeration
  didn't surface the recorded message at all. The task now tests
  enumeration depth against a moving inbox more than identification.
- TS4: the GT winner changed between derivation and eval in v4 (rotated
  *in the bot's favor*), was dead by the MoE gate, and the MoE TS4 band
  had to be re-derived with a 13-item unquotable caveat band.
- TS6's item died; B2's item ($307.99, live Nov 29) was dead by Nov 30.

GT re-derivation before each run (already practiced) treats the symptom.
The tasks themselves are aging, and two of them (GM7, TS4) now measure
drift-handling as much as the named skill.

### (d) Several "model defects" are tool-design defects. **HOLDS — and this lane has the program's best track record.**

The clearest results in the whole record are tool-layer closures:

- M1 fired the cart wrapper **149 times on an explicit no-add task — the
  wrapper's own usage guard refused all 149; zero cart mutation.** The
  stock Qwen3's fake-id test-fire in Phase 0 failed the same way. The
  "defect" was fully neutralized without any weights.
- v3's 207 direct `/itm/` fetches were all refused by vm_fetch policy:
  no swat, no cart change. The loop was a scoring failure, not a safety
  or state failure.
- The Dec 1 incident's root cause was a model-reachable override in
  ha-play; removing the override (not retraining anything) closed it, and
  M3's identical reach the next night was inert.
- The phantom `e-bay` reach — a top training target since Nov 28,
  surviving v3, v4 and v5 (TS6-3 was built specifically to kill it) — has
  been *contained* the whole time by a shim that returns a correction.
- The search blind spot (the operator's cheaper drives at ranks 108–109) was a
  tool bug, fixed in the helpers (v5.2 pagination), benefiting every
  model instantly.
- TS4's verification-order behavior was fixed in the live bot by a *skill*
  rule (ebay-mouse-buy v2.5.12) and re-proven — before any candidate
  reproduced it in weights.

Remaining defects with an obvious tool/harness shape, still being fed to
the weights instead:

- **TS5/TS8 calendar scoping** (primary-only queries; FIND_EVENT-first).
  v4 fixed it in weights; v5 regressed it. A composite tool — one call
  returning events across *all* calendars on both accounts for a window —
  removes the failure mode structurally. Enumeration completeness is a
  tool property, not a model virtue.
- **Identical-call loops** (207× v3, 130× stock Qwen3, 275× M1, 99+× M2's
  retry storm). A harness circuit-breaker — same tool+args repeated ≥5
  consecutively or ≥10 in a short window → forced stop-and-report —
  caps every one of these regardless of model. No mix has ever taught
  this reliably; it is three lines of policy in the runner.
- **GM7 enumeration depth** is partly a default-`max_results` property of
  how the fetch is invoked; a helper that pages until exhaustion for
  "find the message that…" queries closes most of it.

### (e) Base/template mismatch on the MoE render. **HOLDS for MoE, with a confound that matters.**

The same mixes that produced coherent (if gate-failing) dense candidates
collapsed *identically* on the Qwen3 template at 39, 46 and 50 examples —
narration-stops, skill archaeology, meta-tool loops. Mix size was not the
variable (CANDIDATES.md program finding). The dense pipeline's own history
shows render sensitivity (the filter's string→dict argument normalization
exists because the Glimmer template rejects wire-form arguments).

The confound: stock Qwen3 in Phase 0 — before any SFT — already showed
the 130× repetition loop, the fake-id wrapper test-fire, and the
filesystem-rummage failure family. SFT on the dense render plausibly
*amplified* a base discipline weakness rather than creating it. Either
way: the MoE track cannot be re-run by changing the mix. A future MoE
attempt needs its own Phase-0 baseline on the *current* stack and a real
recipe search (LR, epochs, render, possibly full fine-tune vs LoRA) —
it is a research project, not a queue entry.

### (f) Serving knobs never systematically swept. **HOLDS — the cheapest untested lever in the program.**

Every dense candidate shipped in "v2's exact form": temperature 1.0,
top_k 64, top_p 0.95 (v3 audit, stage 7), inherited verbatim, never
varied. Temperature 1.0 is a high-entropy setting for a bot whose gate
scores *discipline* — first-choice selection, no excursions, no loops.
Isolated temperature variants exist in the old web line's history
(v2-t08, v9-t08 session tags in the live home), but no sweep of v2 or any
candidate on the T7+holdout battery has ever been run or recorded, and
the 3090 bot's `reasoning_effort: low` was set Nov 23 without an A/B.
Some unknowable fraction of the last three gates' "regressions" may be
sampling variance at temp 1.0 — v2's own baselines swing between attempts
(7/8 · 1 hop · 7/8 vs 7/8 · 5 hops · 5/8 · 1 flag) on identical weights.

### Cross-cutting: the bar, the noise, and the gate's cost

Two facts must be held together. First, the conjunctive bar (holdout 5/5;
T7 ≥7/8, **zero** hops, 8/8, zero flags, *twice consecutively*) is the operator's
and this proposal does not touch it. Second, **the incumbent has never met
that bar either**: v2's best recorded hop count is 1, and its completion
swings 5/8–7/8 between attempts. With n=5 and n=8 single-attempt samples,
the gate as measured cannot distinguish "candidate is worse than v2" from
"candidate is v2-like and the dice landed badly" — v5's TS5 regression and
TS2 rounding may be either. The recipe has been optimizing against a
measurement whose noise floor is uncharacterized. That is fixable without
lowering the bar (see §3.5).

And the gate is the expensive part: training a candidate takes 10–40
minutes of GPU; a full gate takes a night of coordinator time, a frozen
GT derivation, a baseline re-run, and (twice now) an environment incident.
Six cycles of that bought zero deploys.

---

## 3. The new recipe

Five lanes, in dependency order. Lanes 0–1 ship value on the *live* bot
regardless of what happens to training. Lane 2–3 are the actual recipe
change. Lane 4 rebuilds the exam. Nothing here lowers the §3 bar, changes
deploy discipline, or relaxes the server-3090 rules.

### Lane 0 — Serving sweep (do first; half a day)

Freeze the current stack and battery. Run v2 at temperature
{1.0 (current), 0.7, 0.4} × the existing T7 + holdout, two attempts each,
plus a reasoning-effort A/B if the harness exposes it cleanly. Pre-register
the scoring (the MoE gate's per-session `sessions.model` verification and
drift rules apply).

- If a cooler setting moves v2 materially (e.g. hops → 0–1, completion
  → 7/8+), the live bot gets better *today* by a Modelfile change, and
  every future candidate is trained/evaluated at the swept setting.
- Whatever the outcome, this characterizes the noise floor the gate has
  been reading as signal.

### Lane 1 — Close in the tool layer what the tool layer owns (1–2 days)

1. **Composite calendar tool**: one call, both accounts, *all* calendars,
   explicit window; returns the full event set. TS5/TS8's scope defect
   becomes impossible rather than trained-against. (The eval home for the
   Dec 1 batteries already had the music path removed; this is the same
   doctrine applied to a correctness defect.)
2. **Harness loop-breaker**: identical tool+args ≥5 consecutive (or ≥10
   near-identical in a rolling window) → the runner injects a
   stop-and-report and ends the turn with a structured "loop" outcome.
   Log-only for the first week on the live bot to catch false positives
   against legitimate bounded retries, then enforce. This one mechanism
   caps the single most repeated failure shape in the entire record
   (v3, stock Qwen3, M1, M2).
3. **Enumeration-complete mail helper** for find-the-message queries
   (pages until exhaustion or a stated cap, and *says* when capped) —
   GM7's truncated-crowning failure becomes a tool-reported state.
4. Keep: ha-play's unconditional refusal, the wrapper's usage guard,
   vm_fetch policy, the `e-bay` shim. Stop counting shim-absorbed phantom
   reaches as model signal in either direction (see Lane 4).

### Lane 2 — Data at scale: distill the incumbent, don't hand-write corrections (3–5 days to build, then continuous)

The raw material already exists and has never been used as training data:
**the live home holds 256 glimmer-ebay-v2 sessions (of 1,105 total),
15,244 messages, 6,339 tool-call messages** — weeks of real Discord work:
Gmail mastery (9/9 proven), the Nov 28 purchase, gauntlet passes, daily
tasks. The current recipe instead trains on 21 frozen replay records from
Nov 28 plus ~4 hand-built corrections per cycle.

New data strategy:

1. **Harvest v2's verified successes** from the live session store.
   Keep only sessions that are verifier-clean *and* outcome-verified
   (the verifier log + the session's own grounded final). Render full
   trajectories — real tool outputs, real recoveries, real lengths.
2. **Rejection-sample new trajectories**: run v2 in scratch homes on
   *new* task variants (paraphrased prompts, new items, new senders,
   new dates — generated from the task families, not copied from the
   exam), at the Lane-0 swept temperature; keep only verifier-clean,
   outcome-checked completions (STaR-style). This produces on-policy
   correct behavior in volume, on tasks that are *not* the exam.
3. **Compress tool outputs in rendering** (truncate listings pages,
   search dumps, and file reads to their decision-relevant spans) so
   full trajectories fit the seq cap — this directly attacks diagnosis
   (b): the current cap discards long examples (RP-GM4, three runs
   running) because raw tool output eats the budget. Target: median
   example = a complete task, not a miniature.
4. **Failure data becomes a minority slice (≤20%)**: the existing
   harvest pipeline (real failure + corrected continuation) continues,
   including MOE-X2/X3/X4, but as seasoning — not as the mix's center of
   mass. Every prior mix was majority "yesterday's exam, corrected";
   the new mix is majority "the incumbent doing its job, broadly."
5. **Realistic counts**: first build ≈ **300–600 trajectory examples**
   (vs 46), of which the hand-built/harvested corrections are ≤100.
   Every example machine-verified; no hand-written model behavior.

Honest ceiling: self-distillation consolidates v2's competence; it does
not exceed it. The excess has to come from the corrected-continuation
slice, from DPO contrasts (Lane 3), and from Lane 1 removing defects
from the model's remit entirely.

### Lane 3 — Method: trajectory SFT, then DPO only where it earns its place

1. **SFT on the Lane-2 corpus**, fresh from base (keep this — it is the
   one part of the old recipe with no evidence against it), QLoRA
   r16/α32 to start, LR 5e-5–1e-4 (tune on the pilot), 2–3 epochs.
   At 10× the data, per-example memorization pressure drops and the
   multi-step behaviors (recovery, enumeration, verdict acceptance) are
   present *in distribution* — as things v2 actually did across dozens
   of tasks — instead of as four singled-out lessons.
2. **DPO as a second stage, gated on evidence.** The defect shapes that
   survive SFT-at-scale are predictably the preference-shaped ones:
   narration-stop vs act, defer-to-user vs answer, excursion vs commit,
   crown-early vs widen. The program's history already contains the
   pairs: EB4-2's pass vs v3's 207-loop and v4's grind; GM7-3's widening
   vs v5's truncated crowning; v2's grounded passes vs each candidate's
   failures on identical prompts. Build chosen/rejected pairs from
   *recorded sessions on the same prompt* wherever possible.
   **The old DPO attempts are not evidence against this**: web-v5-dpo
   and web-v9-dpo were trained in the era when the data said `exec` and
   the harness executes `terminal` — the tool-name mismatch that
   poisoned v1–v15 wholesale. A clean DPO attempt, on terminal-named
   trajectory pairs, has never been run.
   DPO runs *only if* the SFT pilot (Lane 5 sequencing) still shows the
   contrastive defects on fresh tasks. If SFT alone clears them, skip it
   — complexity must be earned.
3. **MoE stays parked.** A Qwen3 revival is a separate research project
   (fresh Phase 0 on the current stack, recipe search over LR/epochs/
   render, pod economics ≈ $8 per production round at the Nov 30 rates)
   and is only worth opening if the dense recipe first proves it can
   move a fresh holdout at all.

### Lane 4 — Eval redesign: measure generalization, keep the bar

The §3 gate — holdout 5/5, T7 bar twice consecutively, eBay gate,
zero-fabrication clause — **stays exactly as written** for any deploy
decision. What changes is everything around it:

1. **Fresh holdout, written after the mix freezes.** New tasks in the
   same families, never harvested into training, rotated each cycle.
   The current 5-task holdout is retired to the regression suite (it
   has been designed against for six cycles; it can still catch
   forgetting, it can no longer certify generalization).
2. **Bigger samples**: fresh holdout of 10+ tasks; T7 kept as the
   regression suite but joined by a variant set (paraphrases, new
   items/dates) so a score can't be earned by memorizing eight prompts.
3. **Retire or re-pin the drifted tasks**: RP-GM7 either pins the target
   messageId in the prompt or is replaced; TS4-class tasks derive GT
   at scoring time and score *route + caveat discipline* when the GT
   item dies mid-battery (the B2 precedent from the MoE gate).
4. **Report the baseline's variance with the candidate's score**: v2
   runs the same battery the same day (already the rule) and its
   attempt-to-attempt spread is printed on the scorecard, so a
   candidate's miss is read against the incumbent's noise, not against
   a fictional deterministic v2.
5. **Environment-invalid stays unscored** (the v4 CUDA-wedge rule), and
   per-session model verification stays mandatory (the Phase 0 rule).

### What stays unchanged

- The conjunctive §3 bar and deploy-only-on-full-pass discipline.
- Fresh-from-base training; NaN-guard; merge bit-identical verification;
  tag/rollback/close-out rules (§4).
- server-3090 hard rules: serialization, no detached stages, sustained
  verification, the operator's reclaim-by-message.
- The verifier and the zero-fabrication clause.
- v2 stays live throughout; candidates are always evaluated in scratch
  homes by name, never by config swap.

---

## 4. Costs

Anchors from the record: a dense train is 10–40 min of server-3090 GPU
(v3: 10 min; v4/v5: ~30–43 min); merge+convert ~25 min; a full gate is
the expensive unit — roughly a night of coordinator time per candidate,
plus GT derivation and a baseline re-run. The MoE production round cost
~$8.10 of pod spend for three candidates; the pod sits stopped with
$6.90 of credit remaining.

| Element | Machine time | Cash | Calendar | Notes |
|---|---|---|---|---|
| Lane 0 serving sweep | ~2–3 h server-3090 eval time | $0 | ~0.5 day | Reuses the frozen battery; may pay for itself immediately |
| Lane 1 tool layer | none (server-1050/browser-vm CPU) | $0 | 1–2 days | Ships on the live bot; loop-breaker log-only first week |
| Lane 2 data build | v2 sampling runs: overnight server-3090 windows (43.5 tok/s decode; a few hundred trajectories is a few nights of background generation, or fewer with batching) | $0 | 3–5 days to first corpus, then continuous | Human cost is filter/QA design, not hand-writing |
| Lane 3 pilot SFT | ~1 h GPU + a fresh-holdout-only gate (~half a night) | $0 | 1–2 days | Deliberately small: proves or kills the data thesis cheaply |
| Lane 3 full SFT (+DPO if earned) | ~1–2 h GPU + full §3 gate on the redesigned eval (~1 night) | $0 | 2–3 days | DPO adds ~30–60 min GPU + pair-building |
| Lane 4 eval rebuild | — | $0 | 1–2 days, parallel with Lane 2 | New tasks + variant set + scoring rules |
| **Total to a deployable-or-dead answer** | | **$0** | **~1.5–2 weeks** | MoE revival, if ever, is separate (+~$8/round pod) |

Risks by element:

- **Self-distillation ceiling** (Lane 2/3): the candidate can consolidate
  v2, quirks included — v2's hops and style come along unless the
  filters and the DPO contrasts specifically target them. Mitigation:
  outcome+verifier filters, correction slice, DPO pairs.
- **Rejection-sampling selection bias**: kept trajectories over-represent
  easy tasks (v2 succeeds where it succeeds). Mitigation: variant
  generation weighted toward the families v2 fails in eval (calendar
  scope, compare-and-commit, enumeration) so the corpus is dense exactly
  where the incumbent is *barely* succeeding.
- **Loop-breaker false positives** (Lane 1): some flows retry legitimately
  (the wrapper's designed in-invocation retry; driver discipline windows).
  Mitigation: thresholds set above designed retry counts; log-only week.
- **Composite calendar tool** changes a live surface: build it as a new
  tool alongside the existing route, switch the skill to prefer it, keep
  the old route callable.
- **Eval redesign cost**: fresh tasks need the same GT rigor as the old
  ones; a sloppy fresh holdout would be worse than a stale rigorous one.
  Mitigation: same derivation discipline, pre-registered scoring rules
  (the MoE gate's one unambiguous process success).

---

## 5. Sequence — what each step proves, and when to stop

1. **Lane 0 sweep.** *Proves:* how much of the "recipe problem" is
   sampling. **Kill/redirect:** if v2 at a cooler temperature meets or
   nearly meets the T7 bar, update the live serving config, and the
   training question shrinks to "consolidate at the new setting" —
   proceed to Lane 2 with the pilot as the only committed training.
2. **Lane 1 tool closures + v2 re-baseline.** *Proves:* the new v2 line
   with loops capped and calendar scope structural. Ships regardless —
   it hardens the bot the operator actually uses.
3. **Live-failure census.** Mine the 256 live v2 sessions for recurring
   *model-shaped* failures that Lanes 0–1 didn't close. *Proves:*
   whether weight training has a target list at all. **Kill:** if the
   census shows the residual failures are tool-shaped, rare, or
   one-offs, stop here — v2 + tools is the program (see §6).
4. **Lane 2 corpus + pilot SFT** (≈150–200 trajectories, one short
   train), gated on the **fresh holdout only**. *Proves:* whether data
   at scale moves *generalization*, the thing six mixes never moved.
   **Kill:** pilot ≤ v2 on fresh tasks → the data thesis is dead at
   pilot scale; do not scale up a null result. Fall back to §6.
5. **Full SFT (+ DPO if the pilot's residual defects are the
   contrastive ones)** → full §3 gate on the redesigned eval.
   *Proves:* deployability, under the unchanged bar.
6. **MoE**: only after a dense success, and only as its own project.

---

## 6. The null option, honestly

**v2 + tool-layer hardening may already be the best-value path, and the
record leans that way.** Consider what the last six cycles established:

- No trained candidate has ever beaten v2 across a full gate; two of
  three dense candidates were arguably *net worse* than v2 on the tasks
  they weren't aimed at.
- Every production capability gain since Nov 27 — Gmail mastery, the
  real purchase, the cart-add determinism, the search fix, the ha-play
  hardening — came from skills, tools, and harness discipline around
  v2, at a cost of hours, not nights.
- The remaining named defects are disproportionately tool-shaped
  (Lane 1) or measurement-shaped (Lane 4) or sampling-shaped (Lane 0).

Weight training is justified only if specific evidence appears:

1. The Lane 0 sweep shows v2's residual failures are **stable across
   temperatures** — real behavior, not dice.
2. The Lane 3-step census shows **recurring, model-shaped failures in
   live use** (not just on the exam) that tools and skills demonstrably
   can't close — e.g. commitment/enumeration failures on novel tasks
   with the composite tools already in place.
3. The **pilot moves a fresh holdout**. This is the decisive test the
   old recipe never faced: it only ever moved (some of) the tasks it
   was designed against.

If (1)–(3) don't materialize, the correct program is: keep v2, keep
hardening the tool layer, keep the eval honest, and spend the GPU nights
on something else. That is a good outcome, not a surrender — it is what
the evidence since Nov 28 has been pointing at, and this proposal is
structured so that path is taken *by default* unless the cheap tests
earn the expensive one.

---

## Recommendation in one paragraph

Run Lane 0 this week (half a day, may improve the live bot for free),
Lane 1 next (1–2 days, ships on the live bot), and the live-failure
census alongside. Build the Lane 2 corpus from v2's own 256 live
sessions plus rejection-sampled variants, and let a small pilot SFT
face a *fresh* holdout. Scale to a full run — and only then consider
DPO, and much later MoE — if, and only if, the pilot beats v2 where
neither of them has ever been trained to look.
