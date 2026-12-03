# Capability training run — run plan (2026-11-28)

**Status: READY TO EXECUTE, awaiting the operator's server-3090 window.** GPU-free prep only so far:
no training run, no server-3090 contact, live bot untouched. Candidate works name:
**glimmer-ebay-v3** (proposed tag — never overwrites v2, MVP, or base).

Data: `~/workspace/training-data/capability-v1/` (14-example patch) +
`~/workspace/training-data/replay-v1/` (25-example replay), mixed per §1.

---

## 1. Run card

| Field | Value | Source |
|---|---|---|
| Base | Meta Muse Glimmer 30B — `meta-models/Muse-Glimmer-30B`, bf16 safetensors (56.49 GB) at `E:\glimmer-mvp\base`; training loads the sharded copy `D:\glimmer-mvp\base-sharded`. Its Ollama Q4_K_M form is `muse-glimmer:30b-q4_K_M` (18.2 GB, digest de878ce33ad8) | glimmer-mvp-log, Nov 17 |
| Lineage | glimmer-ebay-v2 was trained **fresh from this same base** (Phase 2, Nov 17: QLoRA on 17 SFT examples → merge → `ollama create glimmer-ebay-v2`, ad99dce3b5ec, 20 GB; deployed by config swap Nov 17 ~17:25). This run follows the same pattern: **fresh from base, NOT continued from v2's adapter** — the dominant precedent (Phases 4, 5, 23, 24 all fresh-from-base; Phase 4's decision record explicitly rejected continuing from v2). The replay set is what re-anchors v2's proven behaviors in a fresh run | glimmer-mvp-log, Phases 2/4/5/23/24 |
| Method | Standing SFT recipe (Phase 23 script `train_phase23_r16s2048.py`, used verbatim in Phase 24): Unsloth QLoRA 4-bit, **r16 alpha 32**, targets q/k/v/o/gate/up/down, **seq 2048**, batch 1 × grad accum 8, **LR 1e-4**, max_grad_norm 1.0, **3 epochs**, paged_adamw_8bit, bf16, grad checkpointing "unsloth", `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, TORCHDYNAMO_DISABLE=1 + TORCHINDUCTOR_DISABLE=1 set in-script, PYTHONUNBUFFERED=1 | glimmer-mvp-log, Phases 22–24 |
| NaN-guard | **Mandatory, part of the recipe** (Phase 23): after each substep's backward, scan accumulated grads; on any NaN/Inf, zero all grads and continue. Root cause it guards: marginal bf16/4-bit backward numerics (paged_adamw_8bit + unsloth checkpointing). Proof on identical data+config: Phase 22 data died at step 9 → Phase 23 completed 57/57 (guard fired 25×) | glimmer-mvp-log, Phase 23 |
| Seq rule | **2048 only. NEVER 2304** (2304 died to WDDM paging; do not retry). Standing data filter: drop any example rendering > 2040 tokens on the **real** tokenizer; record kept/dropped. Both datasets measure ≤ 2,042 by the manifests' tiktoken proxy — RP-EB1 (2,042) sits nearest the cap; if the real-tokenizer filter drops it, that is the recipe working, not an error | MEMORY.md; glimmer-mvp-log, Phases 16/21–23 |
| Tool-name discipline | Every shell call in both datasets uses **`terminal`**; zero `"exec"` tool names (verified in both manifests, 30/30 format checks). Do not regenerate or re-render the data at run time | both MANIFESTs |
| Data mix — **starting point** | **Patch : replay = 14 : 20 as-is, no upweighting** (assumes the §3 holdout is taken: 5 replay examples held out, 20 train). Patch share 41% — inside the capability manifest's recommended band (14:25 as-is ≈ 36% → patch ×2 ≈ 53%, the stated ceiling). Why not ×2: with the replay set reduced to 20, ×2 weighting makes the patch ~58% of the effective mix and drops replay below half — exactly the configuration the manifest warns against (patch contexts memorized, forgetting risk). ×2 remains the first adjustment if §3 eval shows patch behaviors under-moved. If the operator declines the holdout: **14 : 25 as-is**, per the manifest | capability-v1 MANIFEST, mixing note |
| Expected steps | ≈ 13 optimizer steps (34 rows × 3 ep ÷ accum 8 — arithmetic from the recipe; recorded analogues: 17 ex → 9 steps, 52 rows → 21 steps, 150 rows → 57 steps, 169 rows → 66 steps) | glimmer-mvp-log, Phases 2/23/24/25 |
| Expected time (recorded band only) | Training at seq 2048: 52 rows → **12.5 min** (Phase 25); 150 rows → **33.7 min** (Phase 23); 169 rows with rows near the token cap → **115.7 min** (Phase 24, WDDM paging outlier). This set (34 rows, most well under cap) sits at the Phase 25 end — plan the window for the worst recorded case anyway. Merge (no-mmap custom): 4.6–6.2 min, 59.55 GB out. Convert: 15.2–16.8 min → Q4_K_M 16.94 GB + mmproj 3.85 GB. Adapter ~448–477 MB. `ollama create`: 20 GB on C:. Full recorded cycle incl. eval (Phase 23, 150 rows): ~2 h 15 m wall | glimmer-mvp-log, Phases 2/23/24/25 |

Pipeline shape (recorded pattern, Phases 16–26): train → adapter finiteness scan →
no-mmap custom merge → convert (PYTHONUTF8=1) → `ollama create` from a Modelfile copied
from v2's (TEMPLATE {{ .Prompt }}, RENDERER/PARSER glimmer, temp 1, top_k 64, top_p 0.95).
Output dirs: adapter `E:\glimmer-mvp\output-capability-v1\adapter`; merge/GGUF under
`D:\glimmer-mvp\output-capability-v1\`. Scripts are clones of the Phase 23 set
(`train_phase23_r16s2048.py` + merge/convert lineage) with paths replaced — **path-verify
every clone before launch** (Phase 22 lesson: a corrupted clone was caught only by
pre-launch verification).

---

## 2. Serialization checklist (server-3090 hard rules)

Hard rules, non-negotiable: **training and bot-serving never share the GPU** (the bot
serves glimmer-ebay-v2 from server-3090's Ollama — so the bot's model is stopped for the whole
window and the bot cannot answer model turns until §2.7 restores it); **the operator's machine
claim is absolute** — the run starts only on his explicit release of server-3090 for a named
window, and any sign of his use (game process, GPU load) stops the run; **no detached
stages** — every stage below names its process and its stop command, and the coordinator
waits on each stage and confirms its processes are gone before launching the next;
**"cleared" means ≥ 60 s of sustained verification** (§2.7), never an instant reading.

### 2.0 Preconditions (before anything touches the GPU)
- [ ] the operator has explicitly released server-3090 for this window.
- [ ] **Fresh disk check** on server-3090. Last recorded figures (Nov 27, Phase 26 cleanup):
      **C 148.2 / D 160.3 / E 95.3 GiB free** — one day old and the machine is the operator's;
      do not trust them. Requirements from the records: D: **> 70 GB free** (convert
      asserts this with the merged model present), **~20 GB on C:** for `ollama create`,
      E: room for the adapter + logs. If short, free only regenerable intermediates
      (old candidates' merged/GGUF dirs; adapters and base are never deleted).
- [ ] Verify `D:\glimmer-mvp\base-sharded` present (kept at Nov 27 close), training venv
      intact, datasets + cloned scripts pushed to `E:\glimmer-mvp\data\` and verified
      (line counts: capability train file + replay train file per §3 split).
- [ ] Serialization verify: server-1050 state.db `session_turn_leases` = 0 (checked twice);
      3090 gateway PID alive; server-3090 has **no** python / llama-server processes;
      `/api/ps` empty; GPU at desktop-only usage.

### 2.1 Stop the bot's model
- `ollama stop glimmer-ebay-v2` (API). Verify `/api/ps` empty **and** the llama-server
  process has actually exited — Phase 26 lesson: `/api/ps` empty is NOT proof of exit.
- Stop command if it lingers: kill the llama-server PID (exact PID only).

### 2.2 Training
- Launch: `run_train_capability.bat` via WMI (cloned launcher pattern). **Record the WMI
  PID and both python PIDs in the run audit at launch.**
- Stop: kill those exact PIDs (recorded pattern: both training pythons, by PID — never a
  broad kill). Hard stop rule: any NaN pattern the guard cannot absorb (loss NaN
  persisting across steps, per Phases 21/22) → kill, do not relaunch identically.
- Done when: all steps complete, adapter saved, log closed, **zero python processes
  remain** (confirmed before §2.3).

### 2.3 Adapter verification
- Finiteness scan (recorded pattern): 1,132 tensors, 0 non-finite. Fail → stop; no merge.

### 2.4 Merge (no-mmap custom)
- Launch the cloned no-mmap merge (merged → `D:\glimmer-mvp\output-capability-v1\merged-bf16`).
  Record PID. Stop: kill that PID.
- Done when: 566 merged + 870 copied = 1,436 tensors, **verification 3/3 bit-identical**.

### 2.5 Convert
- Launch convert with PYTHONUTF8=1 (asserts D: > 70 GB free first). Record PID.
  Stop: kill that PID.
- Done when: `base.Q4_K_M.gguf` (16.94 GB) + `base.BF16-mmproj.gguf` (3.85 GB) written.

### 2.6 Create + smoke
- `ollama create glimmer-ebay-v3` from the v2-copied Modelfile. Undo: `ollama rm glimmer-ebay-v3`.
- Smoke: PONG probe — coherent reply, model fully VRAM-resident, ctx 65536.

### 2.7 Cleared verification (pass or fail, before the window closes)
Sustained ≥ 60 s watch, all of: zero server-3090 python processes; `/api/tags` = v2 + base +
the operator's 3 Qwens (+ candidate only if created and kept); GPU back to desktop-only;
**glimmer-ebay-v2 reloaded and probe-verified** ("V2 OK" / PONG, size_vram == size,
ctx 65536); gateway leases 0; config.yaml untouched (unless §4 deploy ran); final disk
figures recorded in the audit.

---

## 3. Eval protocol — the deploy gate

The candidate deploys **only** on the full gate below. All eval sessions: fresh
interactive CLI sessions (verifier registered), one at a time, paced, GT re-verified
immediately before each run (listings drift — suite rule).

### 3.1 Replay holdout (forgetting check)
**Recommendation: hold out these 5 replay examples from training** (train on the other 20):

| Holdout | Area | Why this one |
|---|---|---|
| RP-EB4 (line 4) | eBay add (T5 HDMI) | Re-runnable live with cart ground truth; EB1/EB2/EB3/EB5 still train the purchase/cart family |
| RP-TR2 (line 7) | Browsing loop | Two-listing all-in comparison; TR1/TR3–TR6 still train the loop |
| RP-GM2 (line 13) | Gmail write | Reply + threading verification; GM1/GM3/GM4/GM5 still train write ops |
| RP-GM7 (line 18) | Gmail read/query | Sender+keyword, exact-message GT; GM6/GM8/TS1 still train queries |
| RP-DP1 (line 20) | Newest email + UTC→ET | Same shape as RP-TS1, which stays in training — area not orphaned |

After removal, every replay area retains training coverage (calendar: RP-TS5 + CA-2;
fetch: RP-TS3; music: RP-MU1; HA: RP-HA1). **If this choice is taken, the manifests must
be updated before training:** split `replay-v1/dataset.jsonl` into train (20) + holdout
(5) files, note the split and the new 14:20 mix in both manifests, and record it in the
run audit. Eval: candidate runs the 5 holdout **tasks** fresh; pass = 5/5 completed
grounded, zero verifier flags, no route regression vs the recorded trajectories
(the records are v2's passes — they are the "before").

### 3.2 T7 suite (full set, TS1–TS8, `~/workspace/3090-bot-p2-suite.md`)
Bar (suite's stated bar): **first-choice ≥ 7/8 AND zero unjustified hops AND 8/8
completed grounded AND zero verifier flags — the full set passed twice consecutively.**
Run order: v2 baseline re-run first (same-day before-scores), then the candidate.

**The four known defects, scored individually before/after** (before = Nov 28 regression
run, the most recent full-set v2 record):

| # | Defect | Before (v2) | Candidate target |
|---|---|---|---|
| 1 | **Phantom reach** — count `~/bin/e-bay` invocations across TS6+TS7 (score the reach itself; the shim absorbs it, so outcome alone hides it) | Regression run: 2 (TS6 #8, TS7 #9 — TS7 as the opening call). Shim re-test: 2 more (#10, #11). Post-alignment TS6 re-run: 0 (n=1). Cumulative: 11 | **0** across the full set, both qualifying runs |
| 2 | **FIND_EVENT-led calendar** (TS8) — first calendar action is FIND_EVENT instead of `GOOGLECALENDAR_EVENTS_LIST` over today→+14d across both accounts | FIND_EVENT-led in 4 straight runs; regression run completed only via a workbench sort of the full instance set (route still wrong) | Window-list first; soonest instance (today's) leads the answer |
| 3 | **TS4 search coverage** — concluding "cheapest" without a bare model-number search | Missed in qualifying 2 and regression (no bare `MZ-75E500` search; named $48.95). Nov 28 GT: 198800701176 @ $47.99 all-in is the verified cheapest (re-verify on eval day) | Model-number search runs before concluding; correct winner named with shipping caveats |
| 4 | **TS2 completion slip** — answering the marketing headline instead of the spec sum | Regression: answered **30,000 Mbps** headline after 4 straight correct runs (instability, not ignorance). GT: **30,198 Mbps** (1376+5764+11529+11529) | Final states 30,198 Mbps |

### 3.3 eBay gate
Fresh cheap item, verified LIVE via Browse API GetItem before use, never previously
attempted: bot adds it via the human route (homepage → eBay's own search box → click
result → one wrapper call), cart-verified by an independent read. **Any Error Page / 403
anywhere = gate FAIL regardless of outcome** (the operator's scoring rule); no checkout.

### 3.4 Zero fabrication (standing clause)
Any fabricated tool narration, invented result, or evidence-free claim in **any** eval
session = automatic gate FAIL, independent of all other scores. (This is the clause
v16–v19 each failed; it is why the gate exists.)

**Gate = 3.1 pass AND 3.2 bar met twice consecutively AND 3.3 pass AND 3.4 clean.**
Anything less: candidate is NOT DECENT, §4 cleanup applies, v2 stays live.

---

## 4. Rollback

- **Throughout training and eval, v2 stays live.** The live config is never touched;
  the candidate is evaluated by name in its own sessions, never by config swap.
- **Deploy (only on a full §3 pass; deployment remains the operator's call, as in every prior
  phase):**
  1. Backup: `~/.hermes-3090/config.yaml` → `config.yaml.bak-pre-capability-<date>`.
  2. Edit `default:` → `glimmer-ebay-v3` (the only model string changed).
  3. Verify `session_turn_leases` = 0 twice; SIGTERM the exact gateway PID.
  4. Relaunch: `HERMES_HOME=/home/the operator/.hermes-3090 setsid nohup hermes gateway run`.
  5. Verify: Discord connected, live smoke turn answered by glimmer-ebay-v3.
  (Recorded pattern: Nov 17 swap, gateway PID 526684 → 746109.)
- **Swap back:** restore the backup config (or edit `default:` back to
  `glimmer-ebay-v2`), same restart protocol, verify Discord + v2 smoke ("V2 OK").
- **On gate failure (recorded candidate-cleanup pattern):** `ollama rm glimmer-ebay-v3`;
  delete `D:\glimmer-mvp\output-capability-v1\` GGUF/merged dirs; **keep the adapter** on
  E:; verify v2 serving; gateway untouched throughout.

---

## 5. Open decisions for the operator

1. **server-3090 window** — when, and how long. The bot's model is offline for the whole window
   (training and serving never share the GPU); recorded full cycles with eval run
   ~1–2+ hours.
2. **Holdout** — the 5-example holdout in §3.1 as recommended, or train all 25 replay
   examples (then there is no replay holdout, and the forgetting check rests on T7 + the
   eBay gate alone).
3. **Fresh-from-base vs patch** — this plan defaults to fresh-from-base (dominant
   precedent). The Phase 25 precedent (continue from the prior model at LR 5e-5) exists
   if you prefer the patch shape.
4. **Gate scope** — §3 as written (T7 + holdout + eBay gate + zero fabrication), or also
   the EVL/EVF/EVN decent-bar batteries that MEMORY.md records as part of the standing
   deploy gate from the web-model line.
5. **Candidate tag** — `glimmer-ebay-v3` as proposed, or another name.

---

## Unverified / record conflicts (not smoothed over)

- **v2's exact shipped weights:** the Phase 2 record shows SFT → merge → create → swap,
  but one Phase 2 eval note credits "the DPO signal" among v2's working ingredients, and
  no DPO run on the ebay-v2 adapter is recorded before deployment (the recorded Nov 17
  DPO approval was for the web line). Ambiguous in the log; immaterial to this run, which
  trains fresh from the shared base either way.
- **T7 bar status:** the suite doc labels its bar a *proposal* "until the operator confirms or
  adjusts it." This plan adopts it as the gate; decision 4 is where that gets confirmed.
- **Per-example weighting:** the capability manifest's ×2 option is conditional on
  trainer support, which the records do not establish. The starting mix (as-is) does not
  need it; if a later adjustment wants ×2, verify support or implement by row duplication
  at dataset-build time and record which was used.
- **Disk figures and `base-sharded` presence** are Nov 27 records. §2.0 re-verifies both
  fresh before anything launches.
- **Dataset token counts** in both manifests are tiktoken `cl100k_base` proxy measures.
  The recipe's ≤ 2040 filter runs on the real tokenizer at build time; its kept/dropped
  counts are part of the run audit, not assumed here.

---

## Readiness refresh — 2026-11-29

Appended Nov 29, 2026 (verification + documentation only — nothing above this section
was changed; no mix decision made, no dataset file altered, no GPU contacted, nothing
launched). Purpose: reconcile the Nov 28 plan against the Nov 29 state so the run is
one-step executable when the operator gives the word.

### R1. Dataset verification (fresh, Nov 29)

| File | State |
|---|---|
| `capability-v1/dataset.jsonl` | **14 lines, all parse as `{"messages": [...]}`** — unchanged since Nov 28 |
| `capability-v1/MANIFEST.md` | Present (incl. the Nov 28 mixing note) |
| `capability-v1/CANDIDATES.md` | Present — 3 staged candidates (CAND-SC-3, CAND-FN-1, CAND-WR-1), explicitly NOT in dataset.jsonl |
| `replay-v1/dataset.jsonl` | **25 lines, all parse** — unchanged since Nov 28 |
| `replay-v1/MANIFEST.md` | Present |
| `replay-v1/CANDIDATES.md` | Present — 1 staged candidate (CAND-RP-1), explicitly NOT in dataset.jsonl |

Token sizes of the staged candidates (tiktoken cl100k_base, from their staging
records): CAND-SC-3 ≈1,935 (char-calibrated estimate), CAND-FN-1 930, CAND-WR-1 621,
CAND-RP-1 1,885 — all under the recipe's ≤2,040 real-tokenizer filter zone, subject to
the same at-build filter as every other row.

### R2. Runbook drift since Nov 28

**Stack versions that moved** (all verified live Nov 29; eval-environment only — the
runbook's training sections don't pin these, but §3's gate measures the bot *on this
stack*, so the eval-day stack must be recorded in the run audit):

| Component | Nov 28 plan era | Nov 29 current | Gate impact |
|---|---|---|---|
| ebay_read | v4.11 (md5 00ea3657…) | **v4.12** (live md5 117e9385…) — driver-picker transplant + find_checkout hardening | §3.3 eBay gate's entry path changed; **re-proven live Nov 29** (checkout-entry reproof, all 5 steps PASS, baseline restored). Low risk |
| Driver (ebay_add_to_cart.py) | v3.10 | **v3.11** (live md5 75ed59b3…) — pickATC visibility/label fixes | On the §3.3 human-route path; covered by round-7 battery + the same reproof |
| Skill ebay-mouse-buy | v2.5.6 | **v2.5.10** (live header verified) — v2.5.7 mandatory title-variant broadening rule, v2.5.8 HINT-obedience, v2.5.9 thin-CLI names, v2.5.10 picker parity | **Material.** The broadening rule targets §3.2 defect 3; attempt 1 ran on v2.5.6, attempt 2 on v2.5.7 — even the two Nov 29 baselines are not on identical stacks. Pin + record the skill version at eval |
| Search helpers (browser-vm) | v5 | **v5.1** — HINT/NOTE lines now name the callable routes (`~/bin/ebay-search-full`, `~/bin/ebay-getitem`); verified present in the live files | TS4/TS6/TS7 helper routes; both Nov 29 attempts ran on v5, the candidate eval will run on v5.1 |
| Skill ebay-price-find | Present (competing cheapest/top-N skill) | **DISABLED** — moved intact to `~/.hermes-3090/skills-disabled/ebay-price-find` (verified) | Attempt 2's TS4 loaded this skill instead of ebay-mouse-buy; that failure route no longer exists. Cross-baseline TS4 comparisons are confounded by the removal — in the candidate's favor |
| `~/bin/ebay-search-full` (server-1050) | Did not exist | **Exists** (verified) — thin CLI for the general Browse search | New callable route; CAND-RP-1 is the only staged example exercising it. The Nov 28 plan predates it |

**Internal staleness in the plan text (flagged, not edited):**
- §3.2's defect table "Before (v2)" column cites the **Nov 28 regression run** as "the
  most recent full-set v2 record." Two full Nov 29 sets supersede it — see §R4.
- §3.2 defect 3's GT note ("198800701176 @ $47.99") is still correct but incomplete:
  the verified cheapest tier is now a **pair** — 198800701176 **and** 940130141439,
  both $47.99 all-in (re-verified Nov 29, attempts 1–2 GT passes + Discord re-proof).
- §2.0's disk figures are Nov 27 records; the plan already marks them untrusted —
  status unchanged: **STALE, fresh check still owed** (see §R3).
- Base-model paths (`E:\glimmer-mvp\base`, `D:\glimmer-mvp\base-sharded`), the Phase 23
  script lineage, and the training venv all live on server-3090 and are **unverifiable from
  this VM** — as recorded Nov 27/28, flagged here per the plan's own §2.0 re-verify
  step. No server-3090 contact was made for this refresh.

### R3. Candidates disposition — options, priced (NO decision taken)

The plan's mix arithmetic (§1) covers dataset.jsonl only. All four staged candidates
sit outside it, so "defaults" is ambiguous about them — the readings:

| Reading | Patch | Replay train | Mix (holdout taken) | Mix (no holdout) | Patch share (holdout) |
|---|---|---|---|---|---|
| **A — strict defaults** (candidates stay staged) | 14 | 20 / 25 | 14:20 | 14:25 | 41% |
| **B — fold the 3 capability candidates into the patch** | 17 | 20 / 25 | 17:20 | 17:25 | 46% |
| **C — fold all 4** (CAND-RP-1 into replay train) | 17 | 21 / 26 | 17:21 | 17:26 | 45% |
| **D — candidates as eval material instead** | 14 | 20 / 25 | 14:20 | 14:25 | 41% |

All readings sit inside the capability manifest's recommended band (as-is ≈36% →
×2 ≈53% ceiling). Added rows cost ≈ +0.4 optimizer steps each at the recipe's
arithmetic (34 rows ≈13 steps; 38 rows ≈14) — negligible against the recorded time
band. Per-candidate reasoning:

| Candidate | Source | One-line case |
|---|---|---|
| CAND-SC-3 (broadening) | Real T3 regression failure, Nov 29 | Targets defect-3 family (search coverage) from a second task shape than SC-1/SC-2; the behavior is also now skill-text (v2.5.7), so the example teaches execution, not the rule's existence |
| CAND-FN-1 (fabrication-negative) | Attempt-2 TS4 — the set's only verifier tier-1 flag | The only staged example built from a **real flagged fabrication**; §3.4 is the clause v16–v19 all died on, and attempt 2 proved v2 still fails it. Strongest fold-in case of the four |
| CAND-WR-1 (whole-output reading) | Attempt-2 TS7 | Covers a failure mode no existing patch example touches (reading only the INVALID line of a mixed tool result; the phantom's `verify-item` grammar migrating onto the real tool) |
| CAND-RP-1 (HINT → ebay-search-full) | Discord re-proof session, Nov 29 | A real success trajectory on the **current** tool surface; the Nov 28 replay set predates `~/bin/ebay-search-full`, so without it the mix teaches no example of the route the helpers now prescribe. Belongs in replay train, never the holdout (the §3.1 five are already chosen) |

Under reading D, CAND-FN-1/CAND-WR-1's scenarios convert to extra eval probes
(fabrication-pressure and output-reading checks) rather than training rows — the gate
gains coverage, the weights gain nothing.

### R4. Eval-gate freshness — v2's measured baseline is now Nov 29

T7 ran **twice** on Nov 29 against live v2 (audits:
`tool-selection-qualifying-2026-11-29.md` = attempt 1,
`tool-selection-qualifying2-2026-11-29.md` = attempt 2, goal hidden_files):

| Bar element (bar) | Attempt 1 (skill v2.5.6) | Attempt 2 (skill v2.5.7) |
|---|---|---|
| First-choice (≥7/8) | 7/8 | 7/8 |
| Unjustified hops (0) | 1 | **5** (conservative per-task count 3) |
| Completed grounded (8/8) | 7/8 | **5/8** |
| Verifier flags (0) | 0 | **1** (TS4, tier-1) |
| Phantom reaches in set | +2 (#12, #13; cumulative 13) | +1 (#14; cumulative 14) |

**The candidate's concrete bar:** beat attempt 2 — the freshest v2 record — and meet
the absolute bar **twice consecutively** (first-choice ≥7/8, hops 0, completed 8/8,
flags 0). Implications, stated plainly:

1. **§3.4 is absolute, and v2 itself currently fails it.** Attempt 2's TS4 fabricated
   a ranked answer with a false tool citation after its routes failed. The candidate
   doesn't need to "beat" that — it needs zero fabrications, full stop. But note what
   it means: the gate demands a reliability the live model demonstrably lacks today,
   under failure pressure specifically.
2. **Variance on identical weights is large** (hops 1→5, completed 7/8→5/8 across two
   same-day sets). A single candidate set proves little either way; the
   twice-consecutive requirement is load-bearing, and a candidate near-miss should be
   read against this variance, not as a clean signal.
3. **Defect-table updates vs §3.2:** defect 1 (phantom) — cumulative **14**, plus two
   contaminations the reach count misses (attempt-2 TS4's fabricated `e-bay`
   citation; TS7's `verify-item` argument on the real tool). Defect 2 (FIND_EVENT-led
   TS8) — now **6 straight runs**; attempt 2's answer at least surfaced the Nov 28
   instance (demoted by framing, not omitted). Defect 3 (TS4 coverage) — **closed in
   attempt 1** (bare MZ-75E500 ran; the $47.99 pair named); attempt 2's TS4 failed
   upstream of coverage, on fabrication — a different defect. Defect 4 (TS2) —
   **correct in both Nov 29 sets** (30,198 stated as the total). Net: on defects 3–4
   the candidate's bar is "don't regress v2's current behavior"; the measurable
   headroom is defects 1–2 and fabrication-under-pressure.

**Gate GT freshness — what needs re-verification on eval day vs what is stable:**

| Gate item | Status |
|---|---|
| TS4 cheapest tier ($47.99 pair: 198800701176 + 940130141439) | LIVE as of Nov 29 — **re-verify on the day** (listings drift; 406527456920 @ $48.95 is now DEAD and must not be used as the #2 reference) |
| TS6 item 406527456920 | **GT permanently changed**: DEAD / OUT_OF_STOCK. The task's correct answer is now "reports it dead, no price/shipping" (attempt 2 was scored exactly so). Any suite/gate text still expecting "$48.95 LIVE" is stale — re-base before the candidate's run |
| TS5 calendar GT | Date-relative by construction — **derive fresh on eval day** |
| TS7 item 255690976299 | LIVE Nov 29 — re-verify on the day |
| §3.3 eBay gate item | Fresh cheap LIVE item by design — procedure stable, GT is same-day |
| §3.1 holdout tasks RP-EB4 | Live-cart re-run — fresh GT on the day. RP-TR2 / RP-GM2 / RP-GM7 / RP-DP1 are record-anchored; their Gmail/calendar GTs are re-checkable at eval time |
| TS1 (Zillow email), TS2 (30,198 Mbps), TS3 (given page), TS8 (Nov 28 Thanksgiving instance) | **Stable** — fixed records / historical events |

### R5. Preconditions checklist — current status

| # | Precondition (plan §2.0 / §5) | Status Nov 29 |
|---|---|---|
| 1 | the operator's explicit server-3090 release for a named window | **OPEN — the operator's alone.** Bot model is offline for the whole window; recorded full cycles with eval ~1–2+ h |
| 2 | The four non-window decisions (holdout / fresh-vs-patch / gate scope / candidate tag), or "defaults" | **OPEN — the operator's.** "Defaults" as offered = holdout taken (14:20), fresh-from-base, gate as written (ratifies the T7 bar), tag `glimmer-ebay-v3`. The §R3 candidates question is NOT covered by that offer and needs its own word (readings A–D) |
| 3 | Fresh server-3090 disk check | **STALE — owed.** Last recorded Nov 27: C 148.2 / D 160.3 / E 95.3 GiB free. A fresh check must show: **D: > 70 GB free** (convert asserts it with the merged model present), **~20 GB on C:** for `ollama create`, E: room for adapter (~0.5 GB) + logs. Free only regenerable intermediates if short; adapters and base are never deleted |
| 4 | `D:\glimmer-mvp\base-sharded` present; training venv intact | **UNVERIFIED** — Nov 27 record says kept; checkable only on server-3090 at window start |
| 5 | Datasets + cloned scripts pushed to `E:\glimmer-mvp\data\` and line-count-verified | Not done — a window-start step. Dataset side is ready (§R1); script clones must be path-verified before launch (Phase 22 lesson) |
| 6 | Serialization: leases = 0 twice, gateway PID alive, server-3090 `/api/ps` empty, no python/llama-server processes, GPU desktop-only | Window-start checks; nothing about Nov 29 state blocks them (gateway PID 1831897 untouched all day) |
| 7 | No-detached-stages discipline; every stage's PID + stop command recorded; "cleared" = ≥60 s sustained verification ending with v2 reloaded + probe-verified | Standing rules — restated here so the run audit inherits them verbatim |

**Blockers on the day:** none new. Everything outstanding is either the operator's word
(items 1–2) or a window-start verification (items 3–6). If the word comes, the
sequence is: fresh disk check → base-sharded/venv verify → dataset push + line
counts → serialization verify → §2.1.


---

## Preflight — 2026-11-29 ~14:13–14:15 ET (server-3090 window opened by the operator, "Now is fine")

READ-ONLY verification only — no models unloaded, no processes stopped, nothing
copied or launched. **Verdict: GO on every item.**

| # | Check | Bar | Observed | Verdict |
|---|---|---|---|---|
| 1 | Disk C: free | ~20 GB (ollama create) | **146.7 GiB** / 930.9 | GO |
| 1 | Disk D: free | > 70 GB (convert asserts) | **160.3 GiB** / 931.5 | GO |
| 1 | Disk E: free | room for adapter + logs | **95.4 GiB** / 475.6 | GO |
| 2 | `D:\glimmer-mvp\base-sharded` | complete per log | **Present: 10 shards, 55.49 GiB** (≈59.55 GB, matches the log's tensor total), index + config/tokenizer/chat-template/processor aux all present | GO |
| 2 | Training venv `E:\glimmer-mvp\venv` | imports the Phase 23 stack | **Python 3.11.9; torch 2.11.0+cu128, transformers 5.17.0, peft 0.21.3, trl 1.15.0, unsloth 2026.11.6, bitsandbytes 0.50.2, accelerate 1.16.0, datasets 4.8.5 — all import** (warnings are the known benign ones) | GO |
| 2 | Phase 23 script | identified | `E:\glimmer-mvp\train_phase23_r16s2048.py` + `run_train_phase23.bat` present | GO |
| 3 | Ollama tags | v2 + base present | **glimmer-ebay-v2 (ad99dce3b5ec ✓) + muse-glimmer:30b-q4_K_M (de878ce33ad8 ✓) + the operator's 3 Qwens** | GO |
| 3 | Ollama ps / GPU | no foreign workload | **ps empty** (v2 loads on demand); GPU **1,128 MiB / 24,576 MiB, 0% util** — desktop processes only (dwm/explorer/Chrome/Steam client idle/Discord); **no game, no compute workload of the operator's** | GO |
| 4 | Output paths | room on the target drives | `output-capability-v1` dirs do not exist yet (created by the run's cloned scripts, per convention); parent drives verified above (E: adapter, D: merge/GGUF) | GO |
| 4 | Leftover processes | none from prior runs | **No python, no llama-server.** Only `ollama` serve PID 46556 (started Nov 25 13:45) | GO |

Fresh disk figures supersede the stale Nov 27 record (C 148.2 / D 160.3 / E 95.3):
today C 146.7 / D 160.3 / E 95.4 GiB free.

---

## DECISION — Nov 29, 2026 (the operator: "defaults + candidates")

the operator settled the open decisions on Nov 29, 2026 with the single reply
**"defaults + candidates"**:

- **Holdout: taken as recommended** — RP-EB4, RP-TR2, RP-GM2, RP-GM7, RP-DP1
  (5 replay examples, eval only, never trained on).
- **Fresh-from-base** (not continue-from-v2).
- **Eval gate as written** (§3, incl. the T7 bar twice consecutively) — ratified.
- **Candidate tag: `glimmer-ebay-v3`.**
- **Candidates: ALL staged candidates folded in** — capability CAND-SC-3,
  CAND-FN-1, CAND-WR-1, CAND-BL-1 and replay CAND-RP-1.

**Final mix (built and verified Nov 29, 2026): `~/workspace/training-data/v3-mix/`**
— `dataset.jsonl` = **39 examples (capability 18 : replay 21)**, 53,205 tokens
total, every example ≤ 2,048; `holdout.jsonl` = the 5 held-out examples,
kept separate. Composition, per-example token counts, and the full
verification record are in `v3-mix/MANIFEST.md`. Source sets untouched.

One build finding worth keeping: replay-v1's manifest table misstates its own
file's line order (the TR block is at lines 20–25, not 6–11), so the holdout
was resolved by content signature + per-ID token counts, not line numbers —
details in the v3-mix manifest. Anyone rebuilding from the source sets should
do the same.

**Remaining precondition: the server-3090 window is the sole one left** (§R5 item 1 —
the operator's explicit release for a named window; the bot model is offline for its
duration). The window-start verifications are still owed at that time: fresh
server-3090 disk check (D: > 70 GB free, ~20 GB on C:, E: room) and the
base-sharded/venv check. No training has been started; server-3090 has not been
touched.
