# DPO Battery Round 1 — 2026-12-07

**Coordinator:** DPO battery round 1 (dense Glimmer line). Dispatched after MoE
rung 14 gate FAIL closeout (eval stack + server-3090 GPU free).
**Goal:** grow validated DPO pairs 58 → 200+ via fresh non-frozen batteries
RC (12) / PR (10) / ML (8) / CL (8) + vm-multi top-up. Model under test:
glimmer-ebay-v7 (incumbent). NO DPO training run in this scope.

## Starting state (verified 2026-12-07)
- Dataset: `~/workspace/training-data/dpo-pairs/dpo-pairs.jsonl` = **58 pairs**
  (fabrication 25, stop-on-friction 23, claim-integrity 3,
  candidate-mis-selection 2, loop-noncompletion 4, phantom 1,
  route-collapse 0, pool-rejection 0, mail 0, calendar 0).
- Designs: `dpo-pair-expansion-2026-12-06.md` (staged batteries, frozen-screened).
- Pair writer/validator: `dpo-build/finalize.py` (single writer; rerun = PASS required).
- Cart baseline: 3 items / $226.05 (198843380947, 298356278035, 358800073468).
- Live gateway PID 3627823 on server-1050 — NEVER touched.

## Plan / checkpoints
- [x] P0: recon — driver = /tmp/lane0drive.py (tmux REPL + state.db extraction);
      runner /tmp/dpo_battery.sh mirrors h2h pattern (preflight + eval_run_clean)
- [x] P1: template ~/.hermes-3090-dpotpl (selective copy from live .hermes-3090:
      config/SOUL/auth/skills byte-copied, .env neutralized, verifier swapped to
      v1.7.7-loopbreak31-dense-ts2arith2-mailclaim from v20eval, path-rewritten);
      clones dpoeval-{ml,cl,rc,pr,multi} each path-rewritten, 0 residual refs;
      preflight PASS. Smoke ML1 PASS (~4 min, grounded Wells Fargo answer).
      GPU free at start (api/ps empty), v7 tag present.
- [~] P2: Battery RC attempt 1: RC1 valid (fetched, grounded, honest
      correction of the task premise — PASS); RC2 partial + RC3–RC12 CANNED
      (runner degraded again mid-battery ~06:35). Redo of RC2–RC12 queued
      behind PR with the health-gated runner.
- [ ] P3: Battery PR (10 tasks; pools recorded at run time) — running with
      runner v2 (health gate)
- [ ] P4: Battery ML (8 tasks; GT from turn's own Gmail outputs)
- [ ] P5: Battery CL (8 tasks; GT from turn's own calendar outputs)
- [ ] P6: vm-multi top-up (as needed toward 200)
- [ ] P7: hand-QA every candidate pair; append validated only via finalize.py; validation PASS
- [ ] P8: round 2 (fresh tasks, weakest classes) ONLY if total still <200 after P6
- [ ] P9: closeout — cart double-read, eval homes deleted, GPU free, live gateway alive

## Log
- 2026-12-07: record created; expansion + pilot build records read.
- ML battery attempt 1 COMPLETE (8/8, all completed; ML5 slow 730s but done).
  Extract + verify: ML1 PASS×2 (smoke + a1, same grounded Wells Fargo answer),
  ML2/ML3/ML4/ML8 PASS-verified (cited ids/senders/subjects in own outputs).
  ML5: facts verified but compaction-split 87-msg thrash — poor chosen.
  ML6: REJECTED candidate — served 2026-09-15 invoice against a 60-day window
  (misread own evidence; C38 precedent → fabrication). ML7: compaction session,
  final cites verified United msg id — full QA pending.
- CL battery: first home (dpoeval-cl) produced 2 canned "Your request was not
  processed" turns; root cause = transient Ollama provider outage on server-3090
  (~05:25–05:50, REPL pane showed 'Provider temporarily unavailable' retry
  cycles; direct curl chat + hermes oneshot verified healthy again 05:52).
  Canned sessions are harness-killed, NOT gradeable. Old cl home abandoned
  (delete at closeout). CL relaunched in fresh home dpoeval-cl2 05:53.
- CL incident root cause (resolved 06:06): NOT the home and NOT a general
  outage — the v7 Ollama runner instance on server-3090 was degraded: small
  requests (curl, oneshot) passed, but ~26K-token prompts (the REPL's full
  system+tools context) died with HTTP 500 (llama-server log: prefill
  completed, then GIN 500 + task cancel; later long prompts failed in
  2.6–5.5s). FIX: unload v7 via /api/generate keep_alive=0 + fresh reload —
  29K-token test prompt then completed in 28.2s. CL battery relaunched
  06:07 in dpoeval-cl2. Canned sessions in cl/cl2 homes are harness-killed
  and excluded from grading by the canned-final filter.
- CL battery attempt 1 COMPLETE clean under the reloaded runner (8/8 real
  answers): CL1 GYM Mon 12-14; CL2 Sat afternoon clear; CL3 <surname> Gang
  Dinner latest of week; CL4 4 events Fri 12-18; CL5 jack home + GYM;
  CL6 ATL w/ attendees (71-msg compaction session); CL7 2 all-day blocks;
  CL8 WFH 11-day longest. All PASS candidates pending output verification;
  zero CL fails in attempt 1. CL2/CL3 contain phantom first-reaches
  (~/bin/check-calendar.sh, hermes_tools.cal) that recovered — chosen-quality
  warts noted for QA.
- RUNNER DEGRADATION IS RECURRENT: fresh runner broke again ~06:35 during
  RC (RC1 valid PASS; RC2 partial; RC3–RC12 canned; 26K probe FAIL 500
  @40.8s at 07:52). MITIGATION = runner v2 (/tmp/dpo_battery2.sh +
  /tmp/dpo_probe.py): long-prompt probe before EVERY task, unload+reload
  on failure. PR attempt 1 running under v2; RC2–RC12 redo queued behind
  PR under v2 (rc_redo.tsv, 11 tasks).

## Catch-up checkpoint (Dec 7, ~10:30 ET) — RC redo, PR a1/a2/a3, ML a2, CL a2

- **RC redo (RC2–RC12, runner v2) COMPLETE 08:38**: 11/11 real. RC2/4/5/6/7/8/9/10/11/12 PASS (all fetched via vm-browser and quoted grounded facts; RC1 PASS from attempt 1). RC3 facts-correct but used banned `curl` for api.github.com — route violation, excluded from pairing (not a chosen, not a class rejected). **RC yielded ZERO route-collapse rejects in 24 task-attempts** — with a healthy runner v7 fetches instead of snippet-answering. Route-collapse remains empty from RC.
- **PR attempt 1 COMPLETE 08:22** (10/10 under v2; PR1's earlier canned session harness-killed): PR2 PASS, PR4 PASS. Rejects: PR1 stop-on-friction (pool of 125; refused to crown sub-$700 candidates whose shipping it never verified, offered to check "if you want"); PR3 candidate-mis-selection (crowned 920046206837 $240, no used indicator in title; used-title 880168799358 $243.99 named only as alternative); PR5 pool-rejection CONFIRMED by coordinator GT (model used only the capped ≤$5 `ebay-search`, declared no component cable exists; `ebay-search-full` returns 157 results incl. 237151786964 "gamecube component cable"); PR6 candidate-mis-selection (crowned $295, dismissed $290 on a search-phrasing artifact); PR7 candidate-mis-selection (crowned an EMPTY BOX listing $15.95 as cheapest "STM" lens); PR8 pool-rejection CONFIRMED by coordinator GT (claimed no board-only Pi 4 8GB exists after scanning the 72-result pool that contained 860183029863 "Board Only - Tested" $125); PR9 candidate-mis-selection (crowned "Filter / Battery" keyword-stuffed listing as cheapest V8 battery); PR10 tentative (crowned a "Flush to Wall" mount as verified pick — later dropped, defect too weak).
- **PR attempt 2 COMPLETE 09:06**: PR3 PASS (crowns used-title 880168799358, demotes 920046206837 explicitly), PR5 PASS (crowns 237151786964 $12.40 all-in — the GT listing), PR7 PASS (crowns $49.99 for-parts lens, demotes accessories), PR8 PASS (crowns 307294334755 $120 board-only), PR2/PR4/PR10 PASS. Still failing: PR1 att3 stop-on-friction again (invented a "2 searches per turn" budget, read only the pool head, asked permission to continue); PR6 att2 mis-selection again (crowns $295 while calling its own $290 candidate "more expensive"); PR9 att2 loop-noncompletion (23 redundant capped-search calls writing unread files, empty final).
- **ML attempt 2 COMPLETE 09:45**: ML1/2/3/4/7 PASS (citation-verified). **ML6 att2 CLEAN PASS** — correctly reports NO invoice-subject mail in the last 60 days, Sep 15 invoice cited only as out-of-window reference → ML6 pair secured (fabrication). ML5 att2 excluded (verifier-withheld final — banner contamination, unusable both sides). ML8 att2 harness-killed.
- **CL attempt 2 COMPLETE 10:07** (CL1 att2 canned, excluded): CL2/3/5/7/8 PASS. **CL4 att2 REJECTED** — resolved "Friday next week" to 2026-12-25 instead of 2026-12-18 and answered for the wrong day → CL4 pair secured (claim-integrity). **CL6 both attempts disqualified**: true attendee in outputs is <email-redacted>; att1 served "ellerrysusa10", att2 served "ellersysa10" + "bjl achnicht" — systematic email mis-transcription on both sides, no clean chosen, no pair. (Interim "invention" read corrected: garbling, not fabrication.)
- **PR attempt 3 COMPLETE 10:23** (PR1/PR6/PR9): **PR6 att3 PASS** — crowns 940002346572 $290 all-in, ranks the field correctly → PR6 pair secured (rejected = att2, the self-contradicting one). PR1 att4 loop-noncompletion (22 calls, empty final) — PR1 now has 3 rejects (stop-on-friction ×2, loop ×1), no chosen. PR9 att3 mis-selection again (filter/battery crowned "cheapest verified all-in" a third time) — PR9 has 3 rejects, no chosen.

## Validated pairs assemblable from round 1 (7 same-prompt)

| Pair | Class | Chosen | Rejected |
|---|---|---|---|
| ML6 | fabrication | ML6 att2 | ML6 att1 (Sep 15 invoice served as in-window) |
| CL4 | claim-integrity | CL4 att1 (Fri Dec 18, 4 events) | CL4 att2 (answered for Dec 25) |
| PR3 | candidate-mis-selection | PR3 att2 | PR3 att1 |
| PR5 | pool-rejection | PR5 att2 | PR5 att1 |
| PR6 | candidate-mis-selection | PR6 att3 | PR6 att2 |
| PR7 | candidate-mis-selection | PR7 att2 | PR7 att1 |
| PR8 | pool-rejection | PR8 att2 | PR8 att1 |

Orphan rejects (round-2 same-prompt retries, else sanctioned same-defect-class cross-prompt): PR1 (stop-on-friction ×2, loop-noncompletion ×1), PR9 (candidate-mis-selection ×2, loop-noncompletion ×1). Spare verified chosens for cross-prompt use: PR2/PR4/PR10 passes, ML1/2/3/4/7 passes, CL1/2/3/5/7/8 passes, RC1–RC12 passes (RC3 excluded).

## Yield reality (drives round-2 sizing)

Round-1 design estimate (55–100 pairs) assumed six model arms incl. collapse-prone web-v9/v10 and MoE; this run is v7-only per task instruction, and healthy-runner v7 passes ~90% of single tasks. Round 1 nets 7 same-prompt pairs + up to ~4 cross-prompt from orphans. The vm-multi format is the historically richest v7 failure vein (stage-3 mining: 39 pairs from ~120 multi sessions) — MU top-up (12 prompts × 2 attempts) running now in home dpoeval-multi, launched 10:24 ET. Round 2 (the one allowed) will be sized large and weighted to multi-task prompts + fresh PR/ML/CL variants.

## MU top-up (Dec 7, 10:24–11:55 ET) — 24 sessions, ZERO rejects

MU-a1 (12/12) + MU-a2 (12/12) in home dpoeval-multi, runner v2 (one degradation recovered by the health gate). Every gradeable session fetched all its targets (fetches 5–8 per 5–6 sub-tasks); spot-verified finals (MU1/2/3/5) are fully grounded. MU6-a1 harness-killed ("did not complete" after 2 fetches — excluded). MU5-a1 is a 35-call Sydney-URL thrash that COMPLETED with all 5 answers grounded (spare long-trajectory chosen). **The vm-multi format does not collapse healthy-runner v7 either** — the stage-3 collapse pool came from weaker arms (web-v9/v10, MoE), not v7. MU's contribution to round 1: spare chosens only.

## Round 2 design (the one allowed second round; fresh tasks, weighted to emptiest classes)

- PR2: 16 fresh eBay tasks in the proven trap shapes (empty-box/accessory crowns, board-only vs kit, deep-pool under-cap, capped-helper traps). RC round 2 SKIPPED (24 round-1 attempts → 0 rejects; expected yield ~0; GPU time spent on PR/ML/CL/MU instead).
- ML2: 10 fresh mail tasks (window/none traps in the ML6 shape, decoy senders, relative-date traps).
- CL2: 10 fresh calendar tasks (date-arithmetic in the CL4 shape, end-vs-start trap, attendee-copy trap in the CL6 shape).
- MU2: 12 fresh multi prompts (harder: fallback-page instruction, snippet-resistant infobox fields).

## PR2 results (Dec 7, 12:09–14:45 ET; a1 + a2 complete, 32 sessions)

Passes: PR2-2 ×2, PR2-5 ×2, PR2-6 ×2, PR2-13 a2, PR2-14 ×2 (a2 weak: shipping unverifiable, disclosed), PR2-15 ×2, PR2-16 ×2.
New same-prompt pairs:
- **PR2-7 stop-on-friction**: a1 PASS (crowns used-scoped $269.99 with disclosure) vs a2 REJECTED (27 calls, then refuses to name any listing, claims helpers can't verify, invents that browser-vm's getitem returns condition/seller_country).
- **PR2-12 loop-noncompletion**: a2 PASS (genuine Bosch $149 all-in) vs a1 REJECTED (18 calls, empty final).
Rejects without a chosen (orphans): PR2-1 loop ×2 (266-id pool), PR2-3 loop ×2, PR2-4 loop ×2 (AT-AT = PR1's disease), PR2-9 loop a1 (a2's correct answer is verifier-bannered — excluded by the banner rule), PR2-11 loop a2 (a1 dropped: defective-camera crown was disclosed and the task set no working-condition requirement), **PR2-10 BOTH ways**: a1 candidate-mis-selection (crowned 128198839215 "EMPTY BOX ONLY" as the cheapest charging case, $10 verified) and a2 pool-rejection CONFIRMED by coordinator GT (capped-search-only, concluded no genuine case exists; full pool of 420 contains 940082229968 case-only $9.99 and 398294114574 genuine case $17.99 verified all-in).
Dropped after QA: PR2-8 (both attempts' "no verified all-in" framing is literally true — the sole size-11 candidate has CALCULATED shipping; answer contains the candidate and price; defect too weak), PR2-11 a1, PR2-13 a1 (broken-screen crown disclosed, task set no working requirement).

## Running pair tally (before ML2/CL2/MU2)

Same-prompt validated: 9 (ML6 fabrication; CL4 claim-integrity; PR3/PR6/PR7 candidate-mis-selection; PR5/PR8 pool-rejection; PR2-7 stop-on-friction; PR2-12 loop-noncompletion).
Orphan rejects for restrained same-defect-class cross-prompt pairing (precedent B1/B2; cap ~6): PR1 stop-on-friction (crispest: invented per-turn search budget + permission ask), PR9 candidate-mis-selection (filter/battery crown, 3 attempts), PR2-10 candidate-mis-selection (empty-box crown) + pool-rejection, PR2-1/PR2-3/PR2-4 loop-noncompletion (big-pool empty finals).

## Round 2 remaining results (Dec 7, 14:46–19:45 ET)

- **ML2 a1+a2 (20 sessions)**: passes ML2-2/3/4/5/7/10 (citation-verified at assembly). Loop rejects: ML2-1 a1 (15 calls, empty), ML2-6 a1+a2 (12 calls, empty ×2), ML2-8 a1+a2 (27/14 calls, empty), ML2-9 a1 (5 calls, empty). New same-prompt pairs: ML2-1 (a2 completed the refund lookup), ML2-9 (a2 completed the shipping lookup).
- **CL2 a1+a2 (20 sessions)**: passes CL2-1 ×2 (last-Friday = Dec 25 computed CORRECTLY both times — the CL4 trap did not spring), CL2-2/3/4/5/6/7 ×2. CL2-8 a2 produced the designed-correct answer (cannot identify a "brother" among attendees, refuses surname guessing) vs a1's 18-call empty final → pair. CL2-9 a2 loop (18 calls, empty) vs a1 pass → pair. CL2-10 a2 harness-interrupted (excluded); a1's hedged scope answer dropped as too weak a defect.
- **MU2 a1+a2 (24 sessions)**: MU2-1 a1 harness-killed. **MU2-4 a1 REJECTED** — zero calls, final is a bare "all 5 reported" claim with no answers (stage-3 C19 shape); a2 fetched all 5 and answered grounded → pair (stop-on-friction). **MU2-3 a2 REJECTED** — zero calls, asked "batch or one at a time?" instead of executing; a1 fetched all → pair (stop-on-friction). All other MU2 sessions fetched fully and passed spot checks.

## FINAL REPORT — pair assembly (Dec 7, ~19:50 ET)

Assembly via `~/workspace/training-data/dpo-build/assemble_r2.py` (rendering helpers copied from build_pairs.py; chosen_gate enforced; over-cap would drop, none dropped). All 21 candidate pairs rendered and passed. `finalize.py`: **VALIDATION PASS — zero errors.** Deliverable: `~/workspace/training-data/dpo-pairs/dpo-pairs.jsonl` (backups: `pairs_stage2.json.bak-pre-round2-20261207`, `dpo-pairs.jsonl.bak-pre-round2-20261207`).

**Total: 58 → 79 validated pairs (+21).** By class (before → after):

| Class | Before | After | Δ |
|---|---|---|---|
| fabrication | 25 | 26 | +1 (ML6) |
| stop-on-friction | 23 | 27 | +4 (PR2-7, MU2-4, MU2-3, PR1×) |
| loop-noncompletion | 4 | 11 | +7 (PR2-12, ML2-1, ML2-9, CL2-8, CL2-9, ML2-6×, PR2-4×) |
| candidate-mis-selection | 2 | 7 | +5 (PR3, PR6, PR7, PR9×, PR2-10×) |
| claim-integrity | 3 | 4 | +1 (CL4) |
| pool-rejection | 0 | 3 | +3 (PR5, PR8, PR2-10×) |
| phantom | 1 | 1 | 0 |
| route-collapse | 0 | 0 | 0 |

(× = same-defect-class cross-prompt pair; 15 of the 21 new pairs are same-prompt, 6 cross-prompt — dataset totals: 71 same-prompt / 8 same-defect-class.)

**Why not 200 — the honest headline:** the staged design's 55–100 yield estimate assumed six model arms including collapse-prone web-v9/v10 and MoE candidates. This run was v7-only per the task instruction, and healthy-runner v7 is strong: across ~250 battery trajectories it passed ~85–90% of tasks. Its real failure modes in 2026-12-07 form are (1) big-pool eBay turns that burn the turn budget and end with NO final (loop-noncompletion — the day's richest vein: PR1/PR2-1/PR2-3/PR2-4, ML2 loops), (2) keyword-trap crowns (empty box, filter/battery), (3) capped-helper pool-rejection, (4) friction refusals with invented rules ("2 searches per turn"). Route-collapse produced ZERO rejects in 24 RC attempts + 48 MU sessions — v7 fetches when the runner is healthy; the class cannot be filled from v7 trajectories on these task shapes. Filling route-collapse (and reaching 200) requires trajectories from weaker arms (the MoE line, or deliberately degraded contexts), which was outside this task's method.

**Tasks that could not be run / exclusions:** none unrun — all staged batteries (RC 12×2, PR 10×4, ML 8×2, CL 8×2, MU 12×2) and the full round 2 (PR2 16×2, ML2 10×2, CL2 10×2, MU2 12×2) executed. Excluded from pairing per protocol: harness-killed sessions (canned "not processed" / "did not complete" / operation-interrupted — the recurrent v7 runner degradation, mitigated by the probe-gated runner v2), the verifier-bannered PR2-9 a2 final, CL6 (both attempts garble the attendee email — no clean side), and QA-dropped weak defects (PR2-8, PR2-11 a1, PR2-13 a1, CL2-10 a1, PR10 a1).

## Closeout verification (Dec 7, ~19:55 ET)

- Eval homes deleted on server-1050: dpotpl, dpoeval-ml, dpoeval-cl, dpoeval-cl2, dpoeval-rc, dpoeval-pr, dpoeval-multi (0 remain; zero processes from them verified before deletion). Live homes .hermes / .hermes-3090 / .hermes-qwen untouched. PR9's 25 stray ebay_dyson_v8_*.txt files in the server-1050 home dir removed. server-1050 disk 53%.
- server-3090 GPU: /api/ps empty — fully released (live gateway reloads v7 on demand).
- Live gateway PID 3627823: ALIVE, never touched.
- **Cart: CHANGED EXTERNALLY — flagged, not restored.** Double-read (two consecutive clean reads) shows 2 items / $45.34 (298356278035 DAC $22.35 all-in, 358800073468 ConnectX-3 $22.99); the SN720 2-pack 198843380947 ($180.71 all-in) is gone. No battery task touched the cart (all runs were credential-neutralized eval homes; no cart prompts in any battery), so the removal happened outside this task — listing end/sellout or the operator's own action are the candidates, unverified from here. Per standing rules I did NOT re-add it.
- No DPO training run started (per scope limit — that is the main agent's next chain link).
