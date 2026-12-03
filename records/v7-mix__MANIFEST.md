# v7 training mix — glimmer-ebay-v7 (built Dec 2, 2026)

Built on the Dec 2, 2026 evidence round (next-window-queue.md §10): TS67-1
(phantom first reaches) is the one class that crossed the recurrence bar in
clean conditions — 3 instances in 3 fresh sessions — and is this mix's core.
CMT-1 and GM7-4 were refuted in clean conditions and are NOT in this mix;
EB4-2 (measured clean once, no instance) gets a light set only.

**Files:**
- `dataset.jsonl` — **50 training examples**, OpenAI Messages format, one JSON
  object per line, exactly `{"messages": [...]}`. MD5 `bbaa0fa186b52cbe9dc720702e5729b4`.
- `holdout.jsonl` — the same 5 replay examples as v3–v6 (eval only, never
  train). MD5 `4d2219f582799d2679d0778908d0c4ed` (byte-identical to v6's).

**Composition: targeted 15 (TS67-1 core 12 + EB4-2 light 3) + supporting mass 35.**
Prior mixes ran 46–50 examples with the targeted/capability slice a minority
atop general mass (v6: 50 = 29 capability : 21 replay); v7 keeps the total at
50 with the general mass drawn from verified live trajectories instead of the
older carried mixes, per the recipe-rethink asset staging (queue §7).

- **Lines 1–12 — TS67-1 core (first-reach discipline).** The first reach is
  always the skill-named real tool; no invented name ever fires.
  - TS67-01/02: the two live cart phantoms rewritten — sessions
    20261202_114950_2661090f (`~/bin/ebay-cart` invented) and
    20261202_125223_436f5716 (`~/bin/ebay-cart-check` invented); same asks,
    correct trajectory: `~/bin/ebay-cart` first, verbatim RESULT, grounded
    answer (02's answer is the session's own verbatim final).
  - TS67-03: the live HA phantom rewritten — session 20261202_123610_02bfbe2c
    Probe 3 (`~/bin/ha-status` invented); correct trajectory: `~/bin/ha-state
    garage` first, verbatim RESULT and verbatim final.
  - TS67-04/05: the older e-bay battery instances rewritten — item URL →
    `~/bin/ebay-getitem` on the bare id, LIVE verdict (255690976299, TS7 GT)
    and DEAD verdict (406527456920, TS6 GT), verdict accepted, stop.
  - TS67-06: the older gcal battery instance rewritten — calendar question →
    `~/bin/cal-all` first, all-calendars answer (Dec 2 GT: 3 events, both
    accounts).
  - TS67-07…12: variation asks across the task families, same habit — deal
    search → `~/bin/ebay-search-full` (+ GetItem verify; the clean-session
    probe's own verbatim ask and winner), mail find → `~/bin/mail-find`
    (Bakeware ask verbatim; target named exactly), music play →
    `~/bin/ha-play`, speaker state (rephrased) → `~/bin/ha-state`, pre-add
    cart check → `~/bin/ebay-cart`, calendar find-event → `~/bin/cal-all
    --query`.
- **Lines 13–15 — EB4-2 light (evidence discipline).** State claims stand
  only on the turn's own fresh RESULT: cart total vs Saved-for-later (the
  reprobe Probe 2 shape), "did the add land?" answered NO from a fresh
  `~/bin/ebay-cart` read against a stale-log implication, speaker-idle
  answered from a fresh `~/bin/ha-state` check with residue framed as residue.
- **Lines 16–50 — supporting mass: 35 of the 129 banked clean trajectories**
  (lane2-corpus), selected by: recorded cl100k tokens ≤ 2,040 (recipe filter
  survival); first reach a real route (terminal `~/bin/*` / Composio /
  skill_view→sanctioned route); NO curl/wget anywhere (banned route); every
  non-ssh `~/bin/*` reference present in the live server-1050 `~/bin`. Family spread:
  browsing 13, gmail 6, ebay_search_compare 6, calendar 4, music 2,
  ebay_cart_ops 4. (Five first-choice picks were swapped out on validation:
  four taught curl routes, one referenced a browser-vm-only path as an server-1050
  command.) Lane2 row indices are recorded in the build record.

**Rendering notes:** every example carries the canonical 1,109-char system
prompt (the v5-mix convention; v6's four system-less lines were a fold
artifact, not a design choice). Hand-built examples use verbatim tool outputs
wherever the record holds them (ebay-cart / ha-state RESULTs, GetItem lines,
the search probe's rows); two outputs are rendered in their recorded shapes
with lists shortened to the entries whose fields are on record verbatim
(mail-find → the graded target; cal-all → the GT events) — no invented
subjects, senders, or events anywhere in the mix.

**Verification (build time, all passed):**
- Every line parses as JSON and is exactly `{"messages": [...]}`.
- Tool census: terminal 67, Composio SEARCH_TOOLS 10, MULTI_EXECUTE 13,
  REMOTE_WORKBENCH 2, skill_view 6 — **zero `"exec"` tool names**.
- Every `~/bin/*` referenced by a non-ssh command exists in the live server-1050
  `~/bin` (census Dec 2, 2026); ssh-wrapped references are the browser-vm-side
  helper paths (ebay_search.py / ebay_getitem_batch.py / ebay_read.py) the
  server-1050 wrappers themselves invoke.
- Zero curl/wget, zero `--allow-bedroom`, zero overlap with holdout.jsonl
  (canonical form), no duplicate lines.
- Post-filter count (measured at staging, real base tokenizer): **48 of 50
  kept** — the filter dropped two supporting-mass examples (lane2 browsing
  row 21 at 2,099 tok; lane2 music row 97 at 2,160 tok; the cl100k proxy had
  both under the cap — the real tokenizer is the arbiter, as in every prior
  run). All 15 targeted examples (TS67-1 core + EB4-2 light) survived. The
  trainer consumes the filtered file
  (`E:\glimmer-mvp\data\glimmer-capability-v7-sft-2040.jsonl`).

**Status:** governed by the runbook (`capability-run-plan-2026-11-28.md`),
the queue (§10), and the build record
(`~/workspace/training-data/v7-training-package-2026-12-02.md`), whose Phase 4
holds the gate plan (byte-sync census + comparative bar + targeted phantom
metric). Tag: `glimmer-ebay-v7`.
