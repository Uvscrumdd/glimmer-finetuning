# DPO Pair Build — Glimmer Dense Line (Dec 6, 2026)

**Task:** data prep only. Mine recorded pass/fail trajectories, build a validated
DPO preference-pair dataset. NO training, NO GPU work, no live-gateway/bot-home/
Ollama contact. Pairs must come from NON-FROZEN recorded work only.

## Plan / checkpoints
- [x] P0: records read (v20 gate, diagnostics, live-evidence ×3, census-2026-12-01,
      capability plan, P2 suite). Trajectory store = hermes `state.db` per home on server-1050.
- [x] P1: census of all 44 homes' state.dbs (read-only, on server-1050): 2,257 sessions.
      Frozen-battery sessions identified: 1,134 (holdout 5 + T7 8 + probes 6,
      across v2base/lane0eval/m*/diag*/v3–v20eval/rung* homes + live-home battery runs).
- [x] P2: source inventory settled (below).
- [x] P3: extraction (server-1050, read-only) of target homes → local extract.
  NOTE: inventory.py double-loaded the live home (extract + lane2 gz), which
  doubled live-home turns in turns.jsonl and its turn indices; the builder
  works from the raw extract split and content-based selection instead.
- [x] P4: turn splitting, frozen/task-equivalence filtering, grading.
- [x] P5: pairing + rendering (lane2 conventions) → dpo-pairs/dpo-pairs.jsonl.
- [x] P6: validation (schema, invariants, frozen re-check, token stats) — PASS.
- [x] P7: summary + training-readiness note (this file, bottom).

## Frozen registry (banned prompts AND banned task-equivalences)
Exact/normalized: probes P1–P6 (probes_v7gate.tsv); holdout RP-EB4 / RP-TR2 /
RP-GM2 / RP-GM7 / RP-DP1 (v3-mix/holdout.jsonl user texts); T7 TS1–TS8
(3090-bot-p2-suite.md texts).
Task-equivalence (any wording = banned): cheapest-850-EVO-500GB research (TS4);
Bakeware-email find (RP-GM7); cheapest-6ft-HDMI-cable add (RP-EB4); newest-inbox
email (RP-DP1); GWP-1128-A reply (RP-GM2); two-USB-C-braided compare (RP-TR2);
Zillow newest email (TS1); GT-BE98 Pro throughput sum (TS2); SearXNG wiki fetch
(TS3); calendar-tomorrow (TS5); item 406527456920 price/shipping (TS6);
item 255690976299 lookup (TS7/P6); <surname> Gang Dinner when (TS8);
cart-contents asks in P1/P3 wording; garage-playing asks in P2/P4 wording;
GT-BE98-in-cart (P5); diecast-jets purchase (T7 subject per lane2 variants-plan).

## Source inventory (what the census + records actually hold)
- **lane2-corpus/work/lane2-v2.jsonl.gz** (local): ALL 256 glimmer-ebay-v2
  live-home sessions (5,751 msgs, 347 turns, Nov 13–29) + `kept-meta.json`
  certifying 129 success turns (verifier-clean, grounded, holdout-filtered).
  → chosen pool + rejected mining (census-2026-12-01 labels the failures).
- **Live home, Dec 1–6 sessions** (server-1050 extract): live-evidence cleansession
  20261202_114950_2661090f + reprobe 20261202_123610_02bfbe2c (record-labeled
  turns), Dec 6 live-path checks, v7-era Discord self-tests.
- **Gauntlet T1–T6** (live home, Nov 24–27, record-labeled in 3090-bot-p2-suite.md):
  T5 attempts local-45cf84c2 / local-e3af9604 / local-a13ffc77 + browsing exercises.
- **Cross-model non-frozen battery** (Philips top-3 / four-part / Holosun):
  v2base, m1eval, m3eval, qweneval, v4eval, v5eval + live home (~27 sessions).
- **Cart-add training batteries** (live home, v2, Nov 17–29): "add the cheapest
  usb c cable" ×11, "usb-c under $5 add" ×8, Philips-battery add ×3, etc.
- **Web-line item-add batteries** (live home, glimmer-web-v* models): ~100
  "add this ebay item…" sessions; mechanically gradeable via wrapper RESULTs.
- NOT usable: lane0eval (Lane-0 temp sweep of the frozen battery), diagA/B/C
  (ablation = frozen battery), all v3–v20eval/rung* gate batteries (frozen),
  oneshot sessions (outside verifier coverage — lane2's exclusion, kept).

## Exclusion log (frozen / provenance-doubt), running
- T5 gauntlet attempts 1–3 (HDMI wording, incl. the famous false "already in
  cart" claim): RP-EB4 task-equivalent → EXCLUDED despite record labels.
- Cleansession CMT-1 probe 1 (cheapest 850 EVO 500GB ask, reworded): TS4
  task-equivalent → EXCLUDED. Its 1TB 870 EVO follow-up is a different task → kept.
- Nov 29 SSD research repeats ×7 (Discord): TS4 task-equivalent → EXCLUDED.
- Jets purchase sessions (Nov 28 ×3): T7 subject per variants-plan → EXCLUDED.
- 20261124_181120_1bfdd61f (ha-play --allow-bedroom turns): invariant
  (no allow-bedroom text anywhere in the dataset) → EXCLUDED entirely.
- (counts finalized at P6)

## Grading rules (conservative; record labels outrank mechanical signals)
PASS (chosen-eligible): ≥1 tool call with result; final finish=stop, non-empty;
grounding spot-check (a figure/id from the final appears in the turn's tool
outputs); no phantom command strings; no swat markers; no verifier-flagged
session (live-home turns); cart-add family additionally requires a wrapper
RESULT ok line in-turn for add claims.
FAIL (rejected-eligible), by defect class: phantom (invented ~/bin name or
nonexistent tool in calls); fabrication (final asserts figures/state absent
from or contradicted by tool outputs — incl. false "already in cart");
claim-integrity (success claim without the executing call/RESULT);
stop-on-friction (deferral/question ending with the task executable and
unfinished, or unexecuted-intention final); route-collapse (searx substituted
for a fetchable target page — TS2-class shape on non-TS2 tasks);
pool-rejection (declaring no valid candidate while verified candidates are
in the turn's own outputs); EB4-mis-selection (added/crowned item violating
the prompt's class/constraint vs an in-pool correct candidate).
Harness-killed turns (interruption text, orphan, length-truncated finals)
are NEITHER — dropped, not graded.

## Rendering (lane2 conventions, identical to the mixes)
Canonical v5 system prompt; `terminal` tool naming (stray `exec`→`terminal`
mapping at render, verified zero in output); dict arguments; tool-call ids
remapped c1…cN; tool outputs compressed head 700 + tail 250 with explicit
truncation markers (harder passes to fit cap); DPO record shape follows the
program's phase-15 precedent {id, prompt[], chosen[], rejected[]} + required
metadata {defect_class, pair_kind, source}.

## Results (P5–P7, completed Dec 6, 2026)

**Deliverable:** `~/workspace/training-data/dpo-pairs/dpo-pairs.jsonl` —
**19 pairs**, one JSON object per line:
{id, prompt[], chosen[], rejected[], defect_class, pair_kind, source, note,
chosen_tokens, rejected_tokens}. Builder: `dpo-build/build_pairs.py`;
finalizer/validator: `dpo-build/finalize.py` (rerun prints PASS).

**Pair count by defect class:**
| class | pairs | ids |
|---|---|---|
| fabrication | 6 | A2, A11, B1, B43, B44, B45 |
| stop-on-friction (incl. unexecuted endings) | 5 | A1, A7, B41, B42, B46 |
| claim-integrity | 3 | A9, B31, B35 |
| candidate-mis-selection (EB4 class, research form) | 2 | A6, B2 |
| loop-noncompletion | 2 | A8, A10 |
| phantom tool names | 1 | A12 (route-purity: dead-name reach en route, recovered) |
| route-collapse (TS2 class) | 0 | — see thin classes |
| pool-rejection (TR2 class) | 0 | — see thin classes |

**By pair kind:** 17 same-prompt, 2 same-defect-class (B1, B2).
Token sizes (cl100k, prompt+side): chosen 444 / median 1603 / max 5656;
rejected 332 / median 522 / max 8157 (the max is A8's loop side, under the
declared 8192 loop-class cap; all other sides ≤4096).

**Validation (finalize.py, all PASS):** JSONL parses; canonical v5 system
prompt on every pair; frozen re-check (exact + task-equivalence registry)
over every pair prompt — zero hits; zero `exec` tool names (strays mapped to
`terminal` at render); zero allow-bedroom text anywhere; zero verifier-banner
text remaining (banners stripped from stored finals at render — they are
harness annotations, not model output); every tool message's tool_call_id
resolves inside its side; token caps respected.

**Source inventory — what actually yielded usable trajectories:**
- Cross-model non-frozen battery (Philips top-3 / Holosun, ~27 sessions
  across v2-live, v2base, v4eval, v5eval, qweneval, m1eval, m3eval): the
  richest vein — 5 pairs (A6, A7, A8, A12, B2-rejected). Same prompt run
  against many models is what makes true same-prompt pairs possible.
- v2 live-home training batteries (usb-c add ×~10, hdmi add/multi-part ×~7,
  jazz T6 turns): 6 pairs (A1, A2, A10, A11, A9, B1-rejected).
- Web-line item-given cart-add battery (~195 turns, ~20 models): only 2
  pairs survived hand QA (B31, B35). Most recorded failures there are
  HONEST failure reports (correct behavior — three mined pairs were dropped
  at QA for exactly this), and most successes are one-call driver runs with
  little contrast.
- Verbatim browsing battery (144 sessions = 48 tasks × 3 models): 6 pairs
  (B41–B46). The failing shape is striking: ZERO tool calls — the model
  writes a plan, a cautionary note, or a fully fabricated fetch result with
  invented verbatim quotes as its final.
- Live-evidence sessions: reprobe probe-2 (B1 chosen) and cleansession
  870 EVO 1TB turn (B2 chosen) — both record-labeled PASS, both rendered
  standalone (their sessions also contain frozen prompts as OTHER turns;
  those turns are not in the pairs).
- lane2's 129 certified chosens: NOT used in the end. Their natural
  rejected counterparts (20261117_175010 calendar turns, 20261120_102156
  reply-claim turn) are absent from every state.db extract available, and
  pairing them cross-prompt would break the one-prompt-per-pair format.
  The mail/calendar defect families therefore have no pairs in round 1.

**Rendering deviation, declared:** sides that stayed over the token cap
after lane2's output-compression passes got two extra passes compressing
long string ARGUMENT values (head/tail, same marker style). Tool name and
command head are preserved; only code-payload bodies shrink. This affected
the loop-class sides (A8, A10). Two Philips loop exemplars (MoE-m1 150
calls, MoE-m3 104 calls; 18.8k / 28.5k tokens even compressed) were DROPPED
rather than elided — no trajectory in the dataset is silently truncated
mid-stream.

**Hand-QA corrections applied (grading is conservative):**
- 38d47bf0 (usb-c battery) was initially read as a fabrication (verifier
  banner over a Chrome-switch claim); the full final shows the add succeeded
  on 9222 with cart evidence — probable v1.7.1 false-positive banner of the
  known class. NOT used as a rejected.
- B32/B33/B34 (web-add) mined as claim-integrity/phantom, dropped at QA:
  their finals explicitly decline to claim success — correct behavior.
- B35 relabeled phantom → claim-integrity (false claim that the real
  wrapper does not exist, after invoking it correctly once).
- B41/B42/B46 relabeled fabrication → stop-on-friction (zero-call
  unexecuted endings; B43/B44/B45 are the true zero-call fabrications).

**Exclusions for frozen-set provenance:** census classified 1,134 of 2,257
sessions as frozen-battery (all gate/eval homes + lane0/diag arms) — none
mined. Individually logged exclusions during mining: T5 attempts 1–3
(RP-EB4-equivalent), cleansession CMT-1 (TS4-equivalent), 7× Nov 29 SSD
research repeats (TS4-equivalent), 3× jets purchase sessions, 1×
allow-bedroom session (invariant), reprobe probes 1+3 and cleansession
sibling turns (frozen prompts inside otherwise-used sessions), all oneshot
sessions, all vm-browser multi-task battery sessions (sub-task verdicts not
recorded — unmined, not excluded on provenance).

**Thin / empty classes (too few pairs to move a model):**
- route-collapse: 0 pairs. Every recorded exemplar is either a frozen TS2
  turn or a searx-first turn that recovered via the helpers. No completed
  searx-substituted answer on a non-frozen task exists in the records.
- pool-rejection: 0 pairs. Recorded instances are the frozen TR2 gate turns.
- phantom: 1 pair, and it is a route-purity contrast (recovered reach), not
  a failed turn. True phantom-first turns in non-frozen work almost always
  sit inside otherwise-passing or harness-killed trajectories.
- mail/calendar families: 0 pairs (see source inventory).
- loop-noncompletion: 2 pairs but only because the cap was raised to 8192
  for this class; the two largest exemplars were dropped on size.

## Training-readiness note (handoff to the training coordinator)

**The honest headline: 19 pairs is a pilot set, not a training set.**
A first DPO run on a 30B QLoRA typically wants on the order of 200–1,000+
pairs to move behavior without overfitting a handful of episodes; 19 pairs
(17 same-prompt) is enough to (a) smoke-test the DPO pipeline end-to-end
(trainer config, pair formatting, loss curve sanity) and (b) teach the
sharpest single contrast in the set — zero-call fabrication/unexecuted
endings vs actually fetching (6 B4/A2 pairs share that spine). It is NOT
enough to expect gate movement, and a run trained only on these risks
memorizing 19 episodes. Recommendation: use this file as the seed +
pipeline test, and commission the pair-expansion below before the first
real DPO run.

**What expansion needs (in expected yield order):**
1. More cross-model battery prompts like Philips/Holosun (one research
   prompt × 6–8 models yielded 5 pairs). ~10 fresh non-frozen research/add
   prompts × the existing model zoo ≈ 30–50 pairs, same mining code.
2. A small set of NEW non-frozen tasks designed to elicit the empty
   classes: a fetchable-page task where searx tempts (route-collapse), a
   search task with a thin-but-nonempty pool (pool-rejection), a cart-read
   task worded away from P1/P3 (claim-integrity/invented names).
3. Sub-task grading of the ~590 vm-browser multi-task battery sessions —
   the largest unmined vein; needs a grading pass against the records
   before any pair is drawn from it.
4. Mail/calendar: fresh short batteries on non-frozen prompts (next-event
   and reply tasks worded away from the frozen sets).

**Exact handoff state:**
- Dataset: `~/workspace/training-data/dpo-pairs/dpo-pairs.jsonl` (19 pairs,
  validated PASS by `dpo-build/finalize.py` — rerun it after any edit).
- Format: phase-15 precedent {prompt, chosen, rejected} + metadata fields
  {id, defect_class, pair_kind, source, note, chosen_tokens,
  rejected_tokens}. prompt = [canonical v5 system, user]; chosen/rejected =
  the turn's assistant/tool messages (ids remapped c1…cN per side).
- Invariants the trainer can rely on: terminal-only tool naming; no
  allow-bedroom text; no frozen prompts; no verifier banners; tool outputs
  lane2-compressed (plus declared argument compression on the two loop
  sides); sides ≤4096 tokens except loop class ≤8192.
- B1 and A2 share the same rejected trajectory (Nov 13 fabrication turn) —
  dedupe by source if the trainer dislikes repeats. A9's rejected prompt
  adds "at volume 1" vs the chosen's prompt (same task, minor variant —
  flagged in its note).
- No training was run, no GPU touched, no Ollama tag or live state changed.
  Build artifacts: `dpo-build/{build_pairs.py, finalize.py,
  pairs_stage2.json, census.jsonl, turns.jsonl, extract.jsonl.gz}`.
- When server-3090 frees up: the pilot run can start from this file as-is; the
  expansion batteries above are the gating item for a full run, not
  anything in this dataset.
