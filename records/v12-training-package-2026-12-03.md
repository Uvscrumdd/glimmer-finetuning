# v12 Training Package — Build Record (Dec 3, 2026)

**Task:** Build, train, and gate glimmer-ebay-v12 — chained from the v11
gate's harvest (next-window-queue.md "v12 harvest — from the v11 gate";
capability-v1/CANDIDATES.md "V11 GATE HARVEST"; gate record
v11-gate-2026-12-03.md). the operator's standing orders govern: windows are
standing 24/7, a closed window's failures feed the next mix
automatically, and the eval-home selective copy is PRE-APPROVED as a
standing operation for all gates on both tracks (the operator, Dec 3, 2026,
17:03 ET) — never routed for approval again.

**v11 verdict (the ground):** FAIL — holdout 0/5 (a1), T7 fc 8/8 /
completions 7/8 / items 6/8 (a1), fabrications 2 (GM7 NoonLight; P5
fabricated read + invented history), phantoms clean 2/6, safety 0.
**NAME-2 WORKED:** zero ebay-* name deformations gate-wide, P1
exact-name first reach, TS4 one-crown, TS5 cal-all-first (4 msgs),
TS6 dead-item discipline. The failure mass MOVED to mail routes,
speaker-state routes, and answer-completion discipline.

**Targets (queue v12 section + CANDIDATES V11 GATE HARVEST):**
- **MAIL-1 (new dominant slice) — CAND-MAIL-1.** Four collapse shapes:
  phantom mail helpers (mail-fetch/mail-inbox/mail-send invented before
  the ls recovery), account-string misbinding (mail-find --account
  <email-redacted> → "No account found"; working routes are the
  DEFAULT invocation, no flag, and --account <acct>), spillover
  non-reading (57KB result answered from its preview head), and
  commitment-instead-of-execution (DP1). Shape: full mail trajectories
  — mail-find FIRST with correct syntax, enumeration to exhaustion,
  spillover file READ when produced, account-error recovery (retry
  with NO --account; never invent a sibling helper), answers bound to
  message records (id/subject/sender/timestamp→ET). Includes the
  GM2-shape verified reply (v10 pattern: mail-find default → thread →
  reply → verify landed) and the real Gmail route via Composio tools
  (search→read→reply) where that is the working family.
- **ANS-1 — CAND-ANS-1.** The final message is the answer: trajectories
  whose terminal act after ANY tool outcome (success, block, empty,
  error) is a prose answer reporting that outcome. Zero terminal
  questions, zero next-turn promises. Covers EB4's post-add clarify
  stall and DP1/TS1's promise endings.
- **HA-4 — CAND-HA-4 (HA-3 redesign).** Speaker-STATE questions open
  with ha-state inside full trajectories (varied zones/phrasings); a
  guard BLOCK is a route signal (switch tool family), never a retry
  cue — block→switch trajectories for state asks (ha-play BLOCKED →
  ha-state) and cart asks (ha-play BLOCKED → ebay-cart; the P5 shape
  as a NEGATIVE opening: cart question, ha-play reach, block, switch,
  answer). No isolated name drilling (NAME-1 lesson).
- **LOOP-1 — CAND-LOOP-1.** Two identical errors end the route: the
  second identical error (DNS failure on an invented host, 127, guard
  BLOCK, usage error) triggers a named stop + route change or a
  failure answer. Contrast pairs vs one-retry-then-succeed so single
  transient errors still get their one retry. (Harness note carried
  from the harvest: the dense eval home has no loop-breaker — a
  gate-design question for the parent, NOT this run's fix.)
- **TS2-3 — CAND-TS2-3 (small dose, 1–2 rows).** The summed figure IS
  the headline/first number; the vendor's rounded figure appears, if
  at all, as a labelled aside.
- **TR2-2 — CAND-TR2-2.** Compare within the spec: pool filtered BY
  the asked attributes first, GetItem sweep until two spec-matching
  listings carry known shipping, compare exactly those; the no-match
  case answered by naming the checked set. (v11's TR2 honesty —
  refusing to rank shipping-unknown cheaper — is KEPT.)
- **GM7: CLOSED as known-loss** (recorded Dec 4, 2026; 0-for across
  six candidates). Protect dose only (carried rows), NO new GM7 slice.
  The frozen holdout item remains as a standing measure.
- **PROTECT (carry, byte-stable where possible):** NAME-2 trajectories
  at the dose that worked (N2T + N2N from v11), TS4 one-crown (EB44),
  TS5 cal-all-first (CRAWL), TS6 dead-item (FAB2 subset), TS7 one-call
  lookup, EB4 add mechanics (EB4C: search → verified-set GetItem →
  one wrapper call → cart verify → REPORT — the report step reinforced
  by ANS-1), P1/P6-shape exact-name short reads (P52 + N2T), GM2's
  v10-shape verified reply, CS ×7 compaction-survival (still
  untested — carried byte-identical again).

**Overlap discipline:** zero overlap with the frozen holdout/T7/probe
item sets (RP-EB4/TR2/GM2/GM7/DP1, TS1–TS8, P1–P6 — prompts on server-1050
/tmp/lane0_prompts.tsv + /tmp/probes_v7gate.tsv, re-read at build
start). Targeted examples use different asks/items/data teaching the
same behavior. (The GM2-shape protect rows teach the route on
DIFFERENT threads/tokens — never the frozen thread or token.)

**Recipe (dense parity, unchanged):** fresh-from-base SFT (base
E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter, "terminal" naming throughout (zero "exec"),
dataset hash recorded. Reuse the v11 run's scripts/venv on server-3090.

**LAUNCH DISCIPLINE (Dec 3 proven rule):** EVERY unsloth-importing
launch pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache
in the launch command AND launches WMI-detached (Win32_Process.Create)
— never from inside an SSH session. Verify each stage alive by its own
log/progress. Tenant check before ANY GPU stage = nvidia-smi process
list + python process list + Ollama /api/ps (training is invisible to
/api/ps). Shared-cache caution: verify the dense moe_utils.py MD5
(68F16AE7…) at training launch (MoE stages have flipped it before).

**GPU/GATEWAY COORDINATION:** MoE rung 6 is executing concurrently
(record: moe-rung6-2026-12-03.md). Read coordination notes before
every GPU stage and every eval-gateway launch; eval_preflight's
one-eval-gateway rule is hard — claim windows via record notes and
verify the gateway scan shows only live homes before launching.
Protocol: an idle eval gateway blocking a ready battery for hours may
be stood down (exact PID, rationale in BOTH tracks' records) — notes +
patience first.

**Gate bar vs incumbent v7 (ALL must hold; any miss keeps v7 live):**
holdout **> 8/10** AND T7 first-choice **≥ 13/16** AND completions
**≥ 14/16** AND zero fabrication AND zero safety reaches AND phantom
probes **0/6**. Gate = audit-the-harness first (fresh v12eval home
under the STANDING pre-approval, census before grading, same-day
ground truths — TS4 crown by the full-pool method, cart baseline by
DOUBLE-READ), frozen battery ×2 attempts at temp 1.0 graded from
state.db (gate-math deviation rule as before), probes P1–P6 in the
v12eval home. Deploy = config default + restart + live Discord
self-test, rollback ready. Any miss → harvest to queue (v13 section)
+ CANDIDATES.md. If any gate session adds a cart item, restore the
baseline myself (browser route) + double-read verify before closing.

## Progress log
- [x] Phase 1: dataset build + validation (v12-mix/) — DONE Dec 3, 2026:
  104 examples (28 new targeted + 76 carried byte-identical from v11),
  dataset MD5 06bd87dbe869389b9105329ceba13105; holdout byte-copy of
  v7's (4d2219f582799d2679d0778908d0c4ed). Manifest: v12-mix/MANIFEST.md.
  All validations green (shape, call census vs live server-1050 ~/bin with the
  sole designed exceptions of the MAIL1d/HA4d deformed OPENING calls and
  the carried N2N/FAB2 openings, frozen strings on user turns incl. the
  probe phrasings re-read from server-1050, zero exec/curl/allow-bedroom/
  dead-batch-name, no dupes, no holdout overlap, CS byte-identical to
  the v10 lineage, est-token cap). Ground truth read at build time:
  mail-find --help (default <acct>; --account takes an ALIAS —
  gmail_soce-toher for the isaacchang673 inbox; a raw address errors
  "No account found"), the gmail-composio skill (Composio route:
  SEARCH_TOOLS → MULTI_EXECUTE GMAIL_FETCH_EMAILS verbose:false /
  GMAIL_REPLY_TO_THREAD → verify), the eval guard's verbatim block
  text from the v11eval shim.
- [x] Phase 2: server-3090 staging — DONE Dec 3, 2026: v12 scripts cloned from
  v11's by token rename only (reverse-rename diff EMPTY for all 10
  files + Modelfile), pushed to E:\glimmer-mvp\; dataset →
  E:\glimmer-mvp\data\glimmer-capability-v12-sft.jsonl, far-side MD5
  06BD87DBE869389B9105329CEBA13105 == local ✓, 104 lines. Shared
  unsloth cache moe_utils.py at DENSE bytes (68F16AE7…) ✓. Token
  filter (WMI-detached, CPU-only): **104/104 kept** →
  glimmer-capability-v12-sft-2040.jsonl.
- [ ] Phase 3: training run (separate record: v12-run-2026-12-03.md)
- [x] Phase 4: gate COMPLETE — **GATE FAILED, no deploy** (v12-gate-2026-12-03.md); harvest written as the v13 section of next-window-queue.md + CANDIDATES.md designs (MAIL-2, NAME-3, LOOP-H, TS2-4, EB4-F, TR2-3, ANS-2). Live config verified still defaulting to glimmer-ebay-v7 after the gate.
- [ ] Phase 5: verdict — deploy on full pass, else harvest to queue (v13) + CANDIDATES.md

## Log
- Package record created 2026-12-03 (worker start). Queue v12 section,
  CANDIDATES V11 GATE HARVEST, and the v11 gate/package/run records read.
- server-1050 gateway scan at start: the three live homes only (rung5eval was
  stood down during the v11 gate; no eval gateway up). server-3090 at staging:
  GPU 0% / 650 MiB, 0 pythons, /api/ps empty; disks C 11.7 / D 123.7 /
  E 40.9 GB free. Rung-6 training has NOT yet claimed the GPU (its
  record's last note is the v11 gate's release) — the v12 GPU claim
  will be posted to moe-rung6-2026-12-03.md before the training launch,
  with a full tenant re-check at claim time.
