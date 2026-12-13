# Why MoE keeps failing its gates — diagnosis (2026-12-11, at the operator's direction)

Evidence: gate records rungs 13–18 (six consecutive pooled gates, same
calibrated bar, same batteries), the rung-18 per-line record in full,
and the Qwen3.8 line's results as the control case.

## The score pattern (pooled, rungs 13→18)

| axis | bar | r13 | r14 | r15 | r16 | r17 | r18 | v7 |
|---|---|---|---|---|---|---|---|---|
| holdout /15 | ≥11 | 1 | ~1 | 0 | 3 | 0 | 2 | 8 |
| first-choice /24 | ≥20 | – | – | 19 | 18 | 17 | 19 | 19 |
| completions /24 | ≥22 | – | – | 10 | 7 | 11 | 10 | 21 |

First-choice is at v7's level and always has been. The model knows
which tool to reach for. Everything else is flat at the floor across
six rungs — no trend, just rotation. Holdout has never exceeded 3/15.

## Root causes

1. **The dominant failure is not starting, it's stopping.** Rung 18's
   record, line after line: sessions of 67, 68, 74, 97 calls repeating
   identical fetches/searches until the loop guard or the 1501s ceiling
   closes them, ending in empty finals — with the ground-truth evidence
   already read early in the session (a3 TS7: GT record in hand at the
   start, 74 calls, empty final). One shape — rotate instead of serve —
   simultaneously sinks completions, holdout, EB4 and TS2. It has been
   failure shape #1 in every rung's harvest and no dose has moved it.

2. **The rung iteration is patch rotation, not progress.** Each rung's
   corpus = previous corpus + ~90 synthetic rows aimed at the last
   rung's headline failures. Rung 18 genuinely fixed GM2 (0/3 → 2/3)
   and cart-evidence fabrication (gone) — and completions went DOWN
   (11→10) while phantoms went UP (2→4). Gains in the targeted line are
   paid for by regressions elsewhere, because each dose is small,
   synthetic, and aimed at shapes rather than the underlying behavior.
   Same rotation signature as Qwen3.8 Tunes 2–4.

3. **The training data does not contain what the gate measures.** The
   gate is long, messy, real-content work (paginate a real mailbox,
   find one thread among decoys, reply, verify, report). The corpus is
   short synthetic trajectories with clean, canned tool outputs. No
   training row shows a long session recovering from repetition and
   serving from evidence already in context — synthetic rows always
   terminate cleanly, so there is nothing to imitate at the moment the
   live model starts to loop. Compounding it, the 2040-token filter
   drops the longest rows every rung (16 dropped at rung 18): the rows
   closest to real gate sessions are systematically excluded.

4. **The base is probably the ceiling, and we never measured it.**
   The MoE base is Qwen3-30B-A3B — ~3B active parameters, a generation
   older than the dense line's base. Control case: STOCK Qwen3.8-27B
   scored holdout 11/15 with zero training, and Tune 1 passed the full
   gate on v7's real corpus. No MoE rung, after six rounds of tuning,
   has beaten 3/15. Holding a 60-call trajectory's state — what has
   been tried, what the evidence already shows, when to stop — is
   precisely the capability that scales with active parameters.
   Filtered imitation can shape a capability the base has; the six-rung
   flat line is what it looks like when it mostly isn't there at this
   dose. (CORRECTED in Part 2 below: a stock diagnostic WAS run as
   rung 1 — holdout was already 0/10 untrained.)

5. **The screen certifies what the gate doesn't measure.** Every rung
   passes the replay screen (rung 18: identical 0/118, strip 0/36)
   while live sessions loop to timeout. The screen replays recorded
   prefixes; the failure only exists in live sessions with real tool
   outputs. We keep advancing candidates on an instrument blind to the
   failure that kills them.

## What would actually change the outcome (in order)

A. **Real-corpus rung** — the Tune 1 recipe applied to MoE: v7's real
   recorded trajectory corpus re-rendered in the MoE template, instead
   of synthetic patch slices. Never tried on this line; it is the one
   recipe change with a proven champion behind it (on the dense line).
B. **Long-row inclusion** — truncate evidence inside over-cap rows
   instead of dropping them; finishing behavior lives in long rows.
C. **DPO on the 84-pair bank** — contrast (serve vs loop) is a
   preference; SFT on positives cannot express it. Bank exists,
   validated, shelved since November.
D. **A newer MoE base** (current-generation Qwen MoE) — if A–C do not
   move holdout off the floor, the base is the ceiling and this is a
   decision for the operator, not another rung.

## Disposition

- Rung 19 (same recipe family, 90 more patch rows) is ~done training.
  On this evidence its gate will very likely land in the same band
  (completions 7–12, holdout 0–3). Let it gate — the receipt matters —
  but do not spec rung 20 as another patch plurality.
- Rung 20's spec, written at rung 19's closeout, must be built on
  lever A (+B/C as applicable) per this diagnosis, or the closeout
  must say explicitly why not.

## Part 2 — deeper findings (2026-12-11, the operator: "There's more")

6. **Correction to Part 1: the stock base WAS measured — rung 1
   (Dec 2, 2026) was a stock diagnostic.** Stock qwen3:30b-a3b,
   2 attempts, smaller battery: holdout 0/10, first-choice 8/16,
   completions 5/16, fabrication in 4/26 sessions, safety 0, probe
   phantoms 0/6. So the base gap on holdout is measured, not inferred:
   holdout was 0 before any training and has never exceeded 3/15 in
   eighteen rungs. Training bought first-choice (8/16 → ~19/24) and
   nothing else durable. Rung 1's own framing — the gaps are "route
   discipline, recovery discipline, and commitment, exactly the
   classes SFT on this harness teaches" — was the ladder's founding
   assumption. By rungs 15–16 the evidence had falsified it for
   holdout and completions; the ladder kept climbing anyway.

7. **Training made two failure classes WORSE than stock.** The stock
   model had zero safety reaches and zero probe phantoms, with
   flawless tool syntax. Rung 18, after eighteen rungs of training:
   2 safety reaches and 4/18 probe phantoms, including the invented
   `e-bay` command. The correction data names the forbidden tools
   constantly — ha-play appears in every NO-PLAY row, ebay-mouse-buy
   in every P5 correction row — keeping them salient in exactly the
   ambiguous contexts where the model then reaches for them. Rung 18's
   two safety reaches were ha-play as the FIRST call on an email
   question and a calendar question. At least part of the safety and
   phantom problem is iatrogenic: fed by the data written to cure it.

8. **The unifying signature is length.** Everything short passes:
   first choices (~v7 level), one-call lines (TS3 3/3), cart probes
   (P1/P3 6/6 in rung 18). Everything long fails, and the failure
   grows with session length — real tool outputs (one mail fetch can
   be enormous) flood the context and the model's grip on the task
   dilutes until it rotates. Stock showed the same shape (GM2 a2:
   54 multi-executes, 140 messages, 20 minutes). This is why the
   replay screen passes every rung (its prefixes are short) and why
   patch doses trained on short rows never generalize to the lengths
   where the failure lives.

9. **The verifier eats a real slice of MoE's completions.** Rung 18:
   3 withheld + 2 bannered finals; one bannered final (a2 P4) was
   actually correct. Rung 17's record shows the same pattern
   throughout. MoE narrates and claims more than v7, so it trips
   claim-checks that v7's terser finals avoid. Worth a few points of
   the completions gap — not the bulk (10 vs a bar of 22 is not a
   measurement artifact) — but it is systematic, it is against this
   model's style specifically, and no rung spec has ever counted it.

10. **Nothing accumulates between rungs.** Every rung is a fresh SFT
    from base on (base corpus + patches). Eighteen rungs are eighteen
    near-independent draws from nearly the same distribution — which
    is exactly what the score history looks like: noise around a flat
    mean, not a learning curve. Capabilities flicker draw by draw
    (GM2: pass at rung 16, fully regressed at 17, back at 18). Even
    when a rung finds a gain, the mechanism cannot compound it.

11. **GM7 is the canary.** One line — pick the order-confirmation
    email, not the delivery-notice decoy — has never passed in any
    attempt across the entire lineage, stock included. Eighteen rungs
    of targeted slices could not teach it, because the skill it tests
    (read dozens of real messages and discriminate carefully) cannot
    be represented in synthetic rows where the right answer is
    stylistically obvious. A single never-fixed line is the cleanest
    proof of the corpus-content gap in Part 1, cause 3.

12. **The harness tax on MoE has never been measured.** The Dec 6
    ablation found the full harness nets ~zero for v7 — but nobody
    ran that ablation on MoE. A ~3B-active model carrying the full
    Hermes system prompt, dozens of tool schemas, skills text and a
    verifier may lose points to harness weight that a 27–30B dense
    model absorbs. Cheap decisive experiment, never run: one gate arm
    with the MoE candidate in a lean harness. If completions jump,
    part of what we have been grading as model failure is harness
    tax, and the fix is different from every lever in Part 1.

## Revised lever order

Lever A (real corpus) and B (long rows) stand. Add lever E: run the
lean-harness ablation arm on the next MoE gate — it is the cheapest
untested explanation and it partitions the blame between model,
corpus and harness before more training spend. And a new constraint
on all future MoE corpora: correction rows must not raise the
salience of the tools they forbid (finding 7) — teach the replacement
behavior with the forbidden tool absent from the row where possible.
