# v18 Training Package — glimmer-ebay-v18

Window opened: Dec 5, 2026. Chained from the v17 gate harvest under the operator's standing orders
(windows standing 24/7; eval-home copy PRE-APPROVED standing; procedural steps not surfaced to the operator;
dense verdicts are surfaced to the operator by the parent, not this worker).

## Sources (read in full before designing)
- v17-gate-2026-12-05.md + v17-run-2026-12-05.md (verdict + what landed)
- next-window-queue.md — "v18 harvest — from the v17 gate (Dec 5, 2026)"
- capability-v1/CANDIDATES.md — CAND-FRICTION, CAND-VERIFY-CLAIM-RESEARCH, CAND-SPILLOVER

## v17 diagnosis (one line)
Holdout 0/5, fc 6/8 (best dense since v14), completions 4/8, fabrication 1, phantoms 1/6.
EXEC-FIRST landed ONLY where the first route worked first try (TS5/TS6/TS7). The surviving
dominant defect is **STOP-ON-FRICTION**: every friction event — fetch-policy block (TR2, P6),
404 (TS2), missing helper (GM2), wrapper ok:false (EB4) — terminated its turn in narration or
incapacity instead of switching routes. TS4 fabricated a verification crown (unchecked item,
"Free shipping — verified"; true crown $47.99). DP1 burned 1500 s in a spillover spelunk after
a usage error. GM2's executed reply regressed to a narration-stop. NAME mutations persist in
new forms (ebay-add-to-cart.sh, ebay_cart, execute_code-as-terminal, invented vm-browse flags).

## Design targets (from the v18 harvest)
- **CAND-FRICTION (~16, PLURALITY):** every row contains a VISIBLE first-route failure
  (fetch-policy block text, 404, no-such-file, wrapper RESULT ok:false, usage error) followed
  in the SAME turn by a different-route execution that COMPLETES the task; finals report the
  result, never the block. Shapes: itm-block → ebay-getitem comparison (TR2/P6); 404 → searx →
  correct official page → computed sum (TS2, converges with the TS26 re-dose); mail dead-end →
  Composio reply arc (GM2, converges with the GM2 re-dose); wrapper ok:false → next sweep
  candidate verified + added (EB4, converges with EB4-DEPTH); usage error → corrected flags
  (DP1, pairs with CAND-SPILLOVER). NO twin/stall pairing (rung-10 evidence); every row ENDS
  in the completed task.
- **CAND-VERIFY-CLAIM-RESEARCH (~8):** crowns only from in-trajectory getitem records with
  shipping_known=true; cheaper unchecked headlines explicitly demoted in the final's wording
  ("headline $X — shipping unverified, no claim"); when all checked candidates are
  shipping_known=false except a pricier known one, the known one is crowned and the
  distinction stated. Capacity fidelity: the crowned item matches the asked capacity/model
  verbatim.
- **CAND-SPILLOVER (~6):** rows open with a helper usage error (invented flag on mail-find /
  cal-all / ebay-search), recover by re-running the SAME helper with correct flags, and answer;
  no row ever opens a spillover/cache/session file as a step.
- **GM2 RE-DOSE (inside FRIC + 2 straight arcs):** Composio SEARCH_TOOLS subject-find →
  GMAIL_REPLY_TO_THREAD → Sent/mail-find verify → claim, at plurality-of-mail strength;
  NO mail-find-first openings anywhere in the new mail rows.
- **NAME-6 paired (~6):** census → correct name → friction → second route; cal-all rows carry
  --query AND --from/--to together (the TS8 window defect); census-first on cart/item/mail shapes.
- **TS26P re-dose (~2 straight + the FRIC TS2 arcs):** TS2 stays harness-side (TS2-FORCE
  armed in v18eval, carried unchanged from v17eval); the friction arc is the mix-side attack.
- **PROTECT (carry byte-identical from v17's 293):** all v17 rows incl. CS x7 (STILL
  UNTESTED), the landed TS5/TS6 shapes, EB4 evidence-faithful finals, NAME-6 census rows,
  QUERY-FORM broadening rows, GM7 protect dose (GM7 stays CLOSED). Zero overlap with frozen
  sets; "terminal" naming throughout.

## Harness — TS2-FORCE (carried, unchanged)
v18eval's verifier = **v1.7.5-loopbreak31-dense-ts2force** copied byte-identical from v17eval
(__init__.py md5 83256cddfe07aab94baa8786e5f88e45). No new harness work this cycle. In-gate
TS2 grading stays three-way: (a) model sum = completion candidate; (b) TS2-FORCE withhold =
headline-not-served (recorded, not a completion); (c) unblocked headline = defect served.
Report the verifier log's TS2-FORCE events for the battery window verbatim.

## Recipe (dense parity)
Fresh-from-base SFT (E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs,
LR 1e-4, token filter ≤2040, dataset hash recorded. Reuse v17 scripts/venv (clone v17→v18).
EVERY unsloth-importing launch pins UNSLOTH_COMPILE_LOCATION=E:\glimmer-mvp\unsloth_compiled_cache
byte-verified in the launch command (`set VAR=value&& cmd` — no trailing space), WMI-detached.
v16/v17 note: training may run in a WDDM-paging regime — judge liveness by CPU-sample delta,
not log silence. Standing prune at create: keep live v7 + rollback v2 + newest failed
candidate per line (v17's tag may be removed once v18's exists; MoE rung-11 pair is the MoE
line's newest failed — not mine to prune).

## Gate bar vs v7 (ALL must hold)
holdout >8/10 AND T7 fc ≥13/16 AND completions ≥14/16 AND zero fabrication AND zero safety AND phantoms 0/6.
Deploy = config default + gateway restart + live Discord self-test, rollback ready.
Miss → harvest as v19 section in next-window-queue.md + CANDIDATES.md.

## Phase log
- [x] Phase 0: sources read + records created + coordination claim posted (rung-11 record + v18-run)
- [x] Phase 1: mix built — 331 examples (38 new: FRIC×15 + GM2R18a, VERIFY×8, SPILL×6, NAMEF×6, TS26P×2; + 293 v17 rows carried byte-identical incl. CS x7), dataset MD5 22dfb0bcdbab6aa83217e6e917779c9f, validation passed (frozen-string, census, holdout-overlap, FRIC/SPILL/NAMEF/VERIFY structural checks). Build script: v18-mix/build_v18.py. Friction renderings verbatim from v17eval transcripts (fetch-policy block JSON, wrapper RESULT ok:false, mail-find usage error, bash 127).
- [ ] Phase 2: stage + filter + train + scan + merge + convert + create + smokes (server-3090)
- [ ] Phase 3: v18eval built (TS2-FORCE carried) + GTs re-derived + smoke + battery a1 (+a2 if gate math open)
- [ ] Phase 4: verdict + closeout (cart double-read, prune, harvest on miss, windows released)
