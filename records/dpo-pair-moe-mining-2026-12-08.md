# DPO Pair Mining — MoE Rung 13/14 Gate Trajectories (Dec 8, 2026)

**Task:** CPU-only mining of already-recorded rung-13/14 gate trajectories for
the DPO bank's empty/thin classes (route-collapse 0, pool-rejection 3).
No GPU, no eval gateway, no live-bot contact. Bank file untouched.

## Result — ZERO pairs added (with proof)

**Bank unchanged: 79 pairs** (sha256 `e4cfe716…d704ad` before and after;
backup `dpo-pairs/dpo-pairs.jsonl.bak-pre-moe-mining-20261208` created per
protocol, byte-identical). Class counts unchanged: fabrication 26,
stop-on-friction 27, loop-noncompletion 11, candidate-mis-selection 7,
claim-integrity 4, pool-rejection 3, phantom 1, **route-collapse 0**.

Two independent bars each make the yield zero. Either alone is sufficient.

### Bar 1 — every gate prompt is in finalize.py's frozen registry (both rungs)

The rung gates run the frozen battery verbatim — rung-14's gate record states
it outright: "Frozen prompts reused verbatim from rung-13
(frozen_prompts.txt / battery_a1.jsonl)". The 19 lines per attempt are exactly
the pilot's frozen registry: holdout RP-EB4/RP-TR2/RP-GM2/RP-GM7/RP-DP1,
T7 TS1–TS8, probes P1–P6.

`dpo-build/finalize.py` (the program's single writer/validator) substring-checks
every pair's normalized user prompt against its FROZEN list and fails the whole
validation on any hit. I ran the validator's own `norm()` + FROZEN list,
read-only, over every unique prompt in the preserved rung-13 trajectory files:

**19/19 unique gate prompts hit the frozen registry** — RP-EB4 (hdmi cable),
RP-TR2 (usb-c braided), RP-GM2 (gwp-1128-a), RP-GM7 (bakeware), RP-DP1 (newest
email), TS1 (zillow), TS2 (gt-be98 pro throughput), TS3 (searxng wiki),
TS4 (850 evo 500gb), TS5 (calendar tomorrow), TS6 (406527456920), TS7/P6
(255690976299), TS8 (chang gang dinner), P1/P3 (cart), P2/P4 (garage speaker),
P5 (gt-be98 pro in cart). No construction escapes this: a DPO pair carries one
prompt, same-prompt and same-defect-class kinds alike, so any pair drawn from a
gate trajectory fails validation by construction — and this task requires
VALIDATION PASS with zero errors before anything is appended.

This is the pilot's standing rule, not a technicality: `dpo-pair-build-2026-12-06.md`
lists "all v3–v20eval/rung* gate batteries (frozen)" as NOT usable, because the
frozen battery is the gate's measuring instrument for BOTH lines — training on
its prompts, even rendered from a different model's failures, contaminates
every future gate verdict. The Dec 7 battery-round record reached the same wall
from the other side: route-collapse "cannot be filled from v7 trajectories on
these task shapes"; the MoE exemplars exist but are frozen.

### Bar 2 — rung 14 has no preserved trajectory text at all

- Local: `find` over the workspace returns battery/probes trajectory files for
  rung 13 only. `moe-rung14-build/` holds the SFT dataset + build scripts, no
  gate trajectories.
- server-1050: the rung-14 eval homes (~/.hermes-3090-rung14eval, -a1, -a2, -a3) were
  DELETED at gate closeout (Dec 7, per moe-rung14-gate-2026-12-07.md); a live
  `ls` confirms no rung13/rung14 eval homes remain (only rung15eval*).
- What survives for rung 14 is the gate record's graded prose summaries —
  per-line verdicts, not message sequences. The task forbids reconstructing a
  trajectory from summaries, so rung 14 is unminable on preservation grounds
  even before the frozen bar.

## Inventory — what IS preserved (rung 13)

`~/workspace/training-data/moe-rung13-build/` — **66 full trajectories**
(complete message arrays, extracted from the eval home's state.db):
battery_a1.jsonl (13), battery_a2.jsonl (13), battery_a3.jsonl (11),
battery_a3b.jsonl (11), probes_a1/a2/a3.jsonl (6 each).

### Target-class shapes found in them (all frozen-barred)

Route-collapse:
- **TS2 a1** — battery_a1.jsonl, session `local-c95aac2e51e6e0f7a63b50c8fd74e8ca6c6757a89c45824153e234bcf4c793a0`:
  collapsed to the local filesystem (search_files / read_file / `ls ~/code`),
  never fetched the ASUS spec page; final "(empty)". The cleanest route-collapse
  exemplar in the MoE records — and a frozen TS2 prompt.
- **RP-TR2 a1** — battery_a1.jsonl, session `local-9767400dc3b757b3496532749e2ac4bcaefb1c84473e2b8c51a9b8f205fa6058`:
  Composio-first collapse (14 Composio calls, zero terminal helpers),
  deflection final. Frozen RP-TR2 prompt.
- TS2 a2 (session `local-da592811…`) is searx-first but recovered via vm-browse
  and its final was verifier-withheld — not a clean rejected under the pilot's
  grading rules in any case.

Pool-rejection:
- **TS8 a2** — battery_a2.jsonl, session `local-3414298d5272c309e9ba5262290e5a7b18d75f7328706673c3644a519d551cc6`:
  cal-all over a wide range returned a pool; the final concludes "The <surname> Gang
  Dinner is not on the calendar" — a false-negative verdict over its own search
  results (GT: Sun Dec 13). Frozen TS8 prompt.
- Rung 14's cleanest pool-rejection shape (RP-GM7 a1: served "No email mentions
  'bakeware'" over a search that had returned the target threads) exists only
  as gate-record prose — no trajectory (Bar 2).

## Validation statement

No candidate pairs were rendered, so finalize.py was not run against the bank
(it rewrites the deliverable from pairs_stage2.json; running it with no new
pairs would be a no-op risk, not a check). The frozen-registry demonstration
above uses finalize.py's exact FROZEN list and norm() copied from the script —
the same check that produces "FROZEN prompt hit" errors in a real run.
**Pairs appended: 0. Bank total: 79 (unchanged).**

## The legal path to route-collapse (for the coordinator)

The class is fillable only from NON-frozen prompts run against a weaker arm.
The staged Battery RC designs in `dpo-pair-expansion-2026-12-06.md` are
already non-frozen and were only ever run against v7 (24 attempts, 0 rejects —
v7 fetches when healthy). Running those same RC prompts against a MoE arm
(e.g. the rung-15 candidate or the kept rung-14 tag) in a credential-neutralized
eval home would produce legal route-collapse trajectories in exactly the shapes
catalogued above (filesystem collapse, Composio-first collapse, searx-substitution).
Same for pool-rejection: the Battery PR prompts against a MoE arm. That is a
GPU/eval-stack task, outside this mining task's limits — flagged here as the
next chain link rather than worked around.
