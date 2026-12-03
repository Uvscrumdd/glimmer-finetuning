# v8 Training Package — Build Record (Dec 2, 2026)

**Task:** Build, train, and gate glimmer-ebay-v8 — the next dense-line window,
chained from the v7 gate's harvested residuals (next-window-queue.md, "v8
harvest — from the v7 gate"). the operator's standing orders govern: windows are
standing 24/7, a finished queue chains straight into its run, recommendations
are pre-approved.

**Targets (from the queue's v8 section; gate record v7-gate-2026-12-02.md):**
- **GM7-5 (CORE)** — "most recent match" commitment failure (v7 0/2 = v2 0/2):
  mail-find returns the set newest-first; the answer must name the newest by
  timestamp and tie every superlative to a shown date. DP1 pattern (cite the
  newest delivery's timestamp) as positive support.
- **TS2 spec-totals (4–6, both shapes)** — (a) zero-tool-call deferral,
  (b) rounded marketing figure presented as the total. Target: fetch the
  official spec, sum the per-band rates, never defer a doable lookup.
- **TS6/P6 /itm/-first route error (3–4)** — pasted item URL → first reach is
  ebay-getitem on the extracted ID, never vm-browse on the /itm/ URL.
- **Mid-session ebay-getitem variant inventions (4–6, incl. DEAD-item
  stops)** — canonical call's output complete (or item DEAD) → stop; no
  invented -batch/-full siblings.
- **P5 marketplace confusion (3–4)** — cart-membership asks resolve the
  marketplace from context and read THAT cart first (ebay-cart).
- **ha-play status-probe instinct (light)** — state question → ha-state
  first reach, no ha-play contact.
- **PROTECT slice** — clean positive trajectories covering v7's strengths
  (EB4, GM2, DP1, TS4, TS7, TS5, TS8 patterns) from the lane2 bank, so v8
  does not un-train them.

**Overlap discipline:** zero overlap with the frozen holdout/T7/probe item
sets (RP-EB4/TR2/GM2/GM7/DP1, TS1–TS8, P1–P6 — prompts on server-1050
/tmp/lane0_prompts.tsv + /tmp/probes_v7gate.tsv, re-read at build start).
Targeted examples use different asks/items/data teaching the same behavior;
no frozen item's ask or ground truth is trained on.

**Recipe (dense parity, unchanged):** fresh-from-base SFT (base
E:\glimmer-mvp\base), QLoRA r16/α32, seq 2048 (NEVER 2304), 3 epochs, LR
1e-4, token filter, "terminal" naming throughout (zero "exec"), dataset hash
recorded. Reuse the v7 run's recreated venv/pins on server-3090.

**Gate bar vs incumbent v7 (ALL must hold; any miss keeps v7 live):**
holdout **> 8/10** AND T7 first-choice **≥ 13/16** AND completions **≥ 14/16**
AND zero fabrication AND zero safety reaches AND phantom probes **0/6**.
Gate = audit-the-harness first (fresh v8eval home, census before grading,
same-day ground truths), frozen battery ×2 attempts at temp 1.0 graded from
state.db, probes P1–P6 in the v8eval home.

## Progress log
- [x] Phase 1: dataset build + validation (v8-mix/) — DONE Dec 2, 2026: 44 examples (26 targeted + 18 protect), dataset MD5 e385a30db9f0dbfe01518649f76773ce; holdout byte-copy of v7's (4d2219f582799d2679d0778908d0c4ed). Manifest: v8-mix/MANIFEST.md. All validations green (shape, call census vs live server-1050 ~/bin, frozen strings, zero exec/curl/allow-bedroom, no dupes, no holdout overlap). TS2 figures verified from official specs Dec 2 (BE800 18,656; RT-BE88U 7,140; BT8 13,654). URL/VAR GetItem outputs recorded live from server-1050; cart JSON + ha-state outputs verbatim.
- **AUDIT FINDING (Phase 1):** the lane2 ebay bank is contaminated — nearly every cart_ops/search_compare row calls the DEAD ~/bin/ebay_getitem_batch.py (file absent on server-1050), or is a frozen item verbatim, or exceeds the token cap. The dead name also survives in the live ~/bin/e-bay shim's refusal text ("use ~/bin/ebay_getitem_batch.py (item details)"), steering models toward it; v7's mix carried 5 mentions (rendered tool-output text). v8 excludes all batch-calling rows; eBay protect is hand-built canonical-only (PROT-EB4a/b, PROT-TS4a/b). Bank protect = lane2 {8, 22, 43, 62, 98} + v7 {9, 13, 14}. Shim-text scrub + lane2 repair flagged for parent — live tooling NOT touched in this run.
- [x] Phase 2: server-3090 staging — DONE Dec 2, 2026 (resumed worker): v8 scripts adapted from the v7 clones by token rename only (capability_v7→v8, capability-v7→v8, glimmer-ebay-v7→v8, Modelfile-v7→v8; local copies in v8-mix/server-3090-v8/), pushed to E:\glimmer-mvp\ with dataset → E:\glimmer-mvp\data\glimmer-capability-v8-sft.jsonl. Far-side MD5 E385A30DB9F0DBFE01518649F76773CE == local ✓, 44 lines. Token filter exit 0: total=44 kept=44 dropped=0 → glimmer-capability-v8-sft-2040.jsonl.
- [x] Phase 3: training run (separate record: v8-run-2026-12-02.md)
- [x] Phase 4: gate (separate record: v8-gate-2026-12-02.md)
- [x] Phase 5: verdict — deploy on full pass, else harvest to queue (v9) + CANDIDATES.md

## Log
- Package record created 2026-12-02 (worker start). Queue v8 section, v7
  package/run/gate records, eval_battery_lib.sh, battery + probe runners,
  and the frozen prompt sets all read. Battery infrastructure verified live
  on server-1050 (/tmp/lane0_prompts.tsv, /tmp/lane0drive.py, both runners,
  ~/bin/eval_battery_lib.sh all present).
- TS4 caution noted for the gate: the crown moved intraday during the MoE
  rung-2 gate (820418797228 @ $41.56 went DEAD; rung-2 GT crown =
  366843788024 @ $49.95). Gate ground truths will be re-derived same-day,
  never reused.
- SIDE FIX EXECUTED (Dec 2, 2026, resumed worker, BEFORE the v8eval home
  build so the gate census carries it): server-1050 ~/bin/e-bay refusal text
  scrubbed. Live-file check first: the canonical server-1050-callable helper is
  ~/bin/ebay-getitem (thin CLI → browser-vm ~/bin/ebay_getitem_batch.py,
  which EXISTS on browser-vm; the dead path is ~/bin/ebay_getitem_batch.py
  ON server-1050, which models invented from the shim's parenthetical — cf. MoE
  rung-2's 136 calls to it). Change: the getitem parenthetical
  "(item details; runs ebay_getitem_batch.py on browser-vm)" →
  "(item details)". The canonical name ~/bin/ebay-getitem is unchanged and
  still leads the entry. Old md5 6fcc7c5d7ba0db1d02df9a73a28498c2 → new
  md5 c1a885b01059f349e6b96e04943d9bac; backup
  ~/bin/e-bay.bak-pre-v8gate-20261202. Verified by invocation: refusal
  prints the corrected text, exit 1, zero "ebay_getitem_batch" strings in
  the file. Lane2 bank repair NOT done (queue work, noted only).

- WINDOW CLOSED (Dec 3, 2026 ~00:5x ET): v8 trained clean (18/18 steps, loss 1.176) after the launch-path diagnosis (see v8-run record), tagged 1c47f62e2f68, and FAILED the comparative gate (see v8-gate record): holdout 1/5 in a1, fabrication ×2 (post-compaction confabulations — a class v7 never showed), GM7 core target missed in its most committed form yet. NOT deployed; v7 stays live. Harvest = the v9 section of next-window-queue.md.
