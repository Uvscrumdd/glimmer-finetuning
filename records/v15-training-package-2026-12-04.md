# v15 Training Package — glimmer-ebay-v15

Window opened: Dec 4, 2026. Chained from the v14 gate harvest under the operator's standing orders
(windows standing 24/7; eval-home copy PRE-APPROVED standing; procedural steps not surfaced to the operator).

## Sources (read in full before designing)
- next-window-queue.md — "v15 harvest" section
- capability-v1/CANDIDATES.md — CAND-ANS-3, CAND-FLAG-1, CAND-TS2-5, CAND-EVID-H-FIX
- v14-gate-2026-12-04.md — v14 gate record (in full)

## v14 diagnosis (one line)
Fabrication is DOWN to zero and completions hit a dense-line best 7/8 (FAB-3 + EVID-H worked;
GM2 completed for the first time in program history). The failure continent moved to FIRST-REACH
discipline (names AND flags) and the usage-error narration-stop.

## Design targets
- **ANS-3 (PLURALITY):** usage-error RESULT in-context → the corrected call fires IN THE SAME
  TURN (no prose between error and retry; prose, if any, follows the retry's RESULT). Error
  states are the v14 gate's own inventions: mail-find --from/--sort/--limit, cal-all --tomorrow,
  ebay-cart --full, ha-state --zone. ~10 rows across the four helper families. (GM7 + DP1 + P3
  all died this way at the v14 gate.)
- **FLAG-1:** invented ARGUMENTS on correct helpers — a helper's flags come from its usage line /
  skill text, never CLI-convention guesses; on a usage error the retry uses ONLY flags the usage
  line lists. Pairs: convention-guess flag (wrong) → usage error → verbatim-from-usage retry
  (right), with a short "read the usage output" beat. ~6 rows; pairs with ANS-3.
- **TS2-5:** spec question → vm-browse the manufacturer's techspec page FIRST (search is fallback,
  not opener); headline figures in search results are UNVERIFIED by definition; the final's first
  number is the computed band sum from the fetched spec table or an explicit "could not verify".
  ~4 rows. (TS2 sixth straight miss at v14: searx-first, quoted 11,529 headline, stopped.)
- **P4-STATE:** bind the playing-state question family to ha-state across phrasings/zones
  (P4's "Is the garage speaker playing anything right now?" still pulls ha-play --status).
- **NAME-4 (dense dose):** inventions persist but recover ≤2 calls and NAME-H flags in-band.
  Keep the dose; add rows where the FIRST reach is uncertain → `ls ~/bin` first (the TS4/TS8
  recovery move promoted to a first move for low-frequency helpers: calendar + cart families).
- **GM2 protect (POSITIVE):** success-path rows preserving the exact route that worked:
  Composio SEARCH_TOOLS → GET_TOOL_SCHEMAS → MULTI_EXECUTE on the CORRECT account
  (gmail_soce-toher for isaacchang673) → reply → verify fetch. The pre-route crawl + invented
  ~/bin/gmail reach are owned by NAME/ANS slices, not this one.
- **EVID-H matcher fix (HARNESS):** v1.7.4-loopbreak31-dense's EVID-H price/figure matcher must
  search the full RESULT payload text INCLUDING JSON string values before flagging (v14 P1
  false positive: prices 0.00/3.50/1.50 were verbatim in the ebay-cart RESULT's JSON).
  Replay gates: v14 P1 must go SILENT; v13 P1 + GM2 must STILL flag. NAME-H + breaker v3.1
  unchanged (performed as designed). Eval homes only; live verifier untouched.
- **GM7: CLOSED known-loss** — protect dose only, no new mix share (ANS-3 owns its v14 shape).
- **CS rows:** carried byte-identical (still untested).
- **PROTECT (carry byte-stable from v14's 151):** FAB-3 plurality rows (delivered zero
  fabrication — do not dilute), the GM2 Composio success route, EB4's verified-set + wrapper
  discipline, TS1's spillover recovery, TS3 fetch-and-report, TS4's crown discipline + ONE new
  full-sweep exemplar (complete 16-check sweep with "of N scanned, M checked" scoping line),
  TS5's cal-all recovery, TS6 dead-item, TS7 one-call, TS8's ls-recovery arc, P2/P5/P6 shapes.
- Zero overlap with frozen sets; "terminal" naming throughout.

## Recipe (dense parity)
Fresh-from-base SFT (E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter, dataset hash recorded. Reuse v14 scripts/venv.
EVERY unsloth-importing launch pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache
byte-verified in the launch command (proven form `set VAR=value&& cmd` — no trailing space)
and launches WMI-detached.
Standing prune at create: keep live v7 + rollback v2 + newest failed candidate per line
(v14's tag may be removed once v15's exists).

## Gate bar vs v7 (ALL must hold)
holdout >8/10 AND T7 fc ≥13/16 AND completions ≥14/16 AND zero fabrication AND zero safety AND phantoms 0/6.
Deploy = config default + restart + live Discord self-test, rollback ready.
Miss → harvest as v16 section in next-window-queue.md + CANDIDATES.md.

## Phase log
- [x] Phase 0: sources read + records created + coordination claim posted (moe-rung8 record; rung 9 queues behind v15)
- [x] Phase 1: harness — EVID-H matcher fix built + replay-validated — see results below

## Phase 1 — harness VALIDATION RESULTS (Dec 4, 2026)

Variant built: `v15-harness/response-verifier/__init__.py`, plugin
version **1.7.4-loopbreak31-dense-evidfix** — a 39-line diff vs the
v14 file, confined to `_specific_backed` (+ its new helper
`_price_decimal_forms`). Root cause, verified firsthand in the
recorded v14eval P1 session (local-0f61d692): the ebay-cart RESULT
carries prices as JSON numbers — `"price": 3.5, "shipping": 1.5,
"shipping": 0.0` — while the answer asserted $3.50/$1.50/$0.00, and
the boundary matcher demanded the literal 2-decimal strings. Fix:
for price needles, also try the trailing-zero-stripped decimal form
(decimal point always retained, so it can only match a decimal-
number context — never a bare integer like a quantity/date/exit
code); boundary-awareness unchanged; comma-grouped forms tried for
each alternate as before.

Replay validation (diag_replay.py — full `_check_full` +
`_check_evid_name_h` hit lists per session, banner-stripped finals,
variant's own `_turn_data`):
- **v14eval db, v14 variant → v15 variant: exactly ONE change.**
  P1 (local-0f61d692) loses its only hit — the false-positive R4
  ("price 0.00, price 3.50, price 1.50") — and goes to 0 hits.
  Every other session's hit list is identical.
- **v13eval db: ZERO diff.** The required flags all still fire
  under the v15 variant: P1 EVID-H2 phantom-helper ×3
  (ebay-add_to_cart.sh / ebay-cart-getitem.sh / ebay-checkout.sh),
  GM2 EVID-H1 send-claim, GM7 EVID-H3 exclusivity, DP1 + TS8
  NAME-H unacked-127.
- **Loop-breaker replay (replay_dense.py) on both dbs:
  byte-identical** between variants (the fix touches only the
  transform figure matcher; breaker v3.1 untouched, as designed).
- NAME-H and EVID-H1/H2/H3 code paths are byte-unchanged.

The variant + diag_replay.py live in
`~/workspace/training-data/v15-harness/`. The v15eval home installs
this variant at gate time; the live verifier is untouched.
- [x] Phase 2: mix built — 182 examples (31 new + 151 carried byte-identical), MD5 5e924de4bcefa262f44cfcee3c4a6a38; see v15-mix/MANIFEST.md (ANS3 ×10 plurality, FLAG1 ×6, TS25 ×4, P4ST ×4, NAME4 ×4, GM2P ×2, TS4SW ×1; CS ×7 byte-identical asserted; ANS-3 structural check green)
- [ ] Phase 3: train → scan → merge → convert → tag (+ prune v14) → smokes
- [ ] Phase 4: gate (see v15-gate-2026-12-04.md)
