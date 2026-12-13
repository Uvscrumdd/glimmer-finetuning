# DPO Pair-Mining Battery — MoE Arm (glimmer-moe-rung15) — 2026-12-08

**Task:** chained next item after the rung-15 gate FAIL closeout. Grow the DPO
pair bank (`dpo-pairs/dpo-pairs.jsonl`, 79 validated pairs at start) by filling
the starved classes — route-collapse (0) and pool-rejection (3) — using
NON-FROZEN prompts only, against the weaker MoE arm glimmer-moe-rung15.

**Design:** Battery RC (12 prompts) + Battery PR (10 prompts) from
`dpo-pair-expansion-2026-12-06.md`. Legal-path rationale:
`dpo-pair-moe-mining-2026-12-08.md` (gate trajectories are frozen-barred;
fresh battery trajectories against a MoE arm are the legal source).

**Rules:** fresh eval home cloned from live .hermes-3090, credentials
neutralized (standing pre-approval Dec 3); verifier = rung-15 gate variant
v1.7.4-loopbreak3-moe-ts2force2-mailclaim-readonlyguard (md5
5c3e4a4af85a9fb703aed33c21161659); repeat_penalty 1.1 on the MoE arm; live
gateway PID 3627823 and live homes NEVER touched; one eval gateway at a time;
cart read-only (RC/PR need no cart writes — skip any prompt that seems to);
eBay swat = negative example only, no retry through it; finalize.py must
print VALIDATION PASS with zero errors BEFORE appending; backup first.

## Checkpoints

- [x] P0 recon: bank = 79 pairs, sha256 e4cfe716…d704ad (RC 0, PR 3). finalize.py renders from pairs_stage2.json (single writer); assembly pattern = assemble_r2.py (render_turn + chosen_gate). server-1050 /tmp tooling intact (lane0drive.py, dpo_battery2.sh, dpo_probe.py, dpo_rc.tsv, dpo_pr.tsv). server-3090: glimmer-moe-rung15 (8f1c6e40a978) + -g (147ebab4ece7) present; GPU tenants = desktop stack only.
- [x] P1 eval home built: ~/.hermes-3090-dpomoe on server-1050 — selective copy from live .hermes-3090 (config/SOUL/auth/skills/plugins/memories), .env = SEARXNG_URL-only stub (0 DISCORD refs), path rewrite verified (0 residual live refs), no state.db. Verifier = rung13_init.py md5 5c3e4a4af85a9fb703aed33c21161659 ✓ + moe_base_plugin.yaml (the rung-15 gate config). Model default = glimmer-moe-rung15-g (the gate's tag: repeat_penalty 1.1 + num_predict 4096 baked in, satisfying the design's rp-1.1-on-MoE rule). Runner variant /tmp/dpo_battery_moe.sh + /tmp/dpo_probe_moe.py (health gate retargeted to the MoE tag). eval_preflight PASS.
- [x] P2/P3 Batteries COMPLETE: 44 sessions (RC 12×2, PR 10×2), all in eval home ~/.hermes-3090-dpomoe, outs copied to ~/workspace/training-data/dpo-battery-moe/{rc,pr}_a{1,2}.jsonl. Two launch incidents, both recovered: (1) first driver launch aborted all batteries — the smoke REPL's auto-gateway (PID 4006438) tripped preflight; killed by exact PID. (2) After RC a1, PR a1 aborted the same way (RC a1's trailing auto-gateway); driver v2 added an eval-gateway drain between batteries and completed the rest cleanly.
- [x] P4 grading + hand-QA: every session digested; coordinator GT re-runs of ebay-search-full for PR1/PR6/PR8/PR10; per-session verdicts in the Log.
- [x] P5 assemble + finalize: **VALIDATION PASS — zero errors. Bank 79 → 84 pairs.** Backups: dpo-pairs.jsonl.bak-pre-moe-20261208, pairs_stage2.json.bak-pre-moe-20261208 (+ .bak-pre-moe-e1e2-20261208).
- [x] P6 closeout: eval home ~/.hermes-3090-dpomoe DELETED; Ollama /api/ps empty (rung15-g unloaded); server-3090 GPU = desktop tenants only, no python/Ollama; live gateway PID 3627823 alive (uptime 2d 10h), never touched. Cart never written (read-only helpers only; the one ebay-cart call was the model's own read in PR3 a1's derailment).

## FINAL RESULT — 2026-12-08

**Bank: 79 → 84 validated pairs (+5). New sha256: d1b71a78f433b13fecb4cde5bb40fa60f675afd88db2235ffb41f03b55ae2068** (was e4cfe716…d704ad). finalize.py VALIDATION PASS, zero errors, stable across re-runs.

| class | before | after | Δ |
|---|---|---|---|
| pool-rejection | 3 | **4** | +1 (E2 PR8) |
| candidate-mis-selection | 7 | **10** | +3 (E3 PR7 empty-box, E4 PR6 Ruffhides-as-Red-Wing, E5 PR5 composite-as-component) |
| loop-noncompletion | 11 | **12** | +1 (E6 PR4 single-item loop, empty final) |
| route-collapse | 0 | **0** | +0 — see below |
| fabrication / stop-on-friction / claim-integrity / phantom | 26/27/4/1 | unchanged | |

Pairs: E2 (pool-rejection, cross-prompt), E3–E5 (candidate-mis-selection, cross-prompt), E6 (loop-noncompletion, cross-prompt). Assembly: dpo-build/assemble_moe.py (E3–E6) + assemble_moe_e1e2.py (E2, compaction-merged turn resolution). Chosen usage: PR2 a1 ×3 (E2, E3, E5), PR2 a2 ×2 (E4, E6) — all MoE-arm, all passed chosen_gate; the triple use of PR2 a1 was accepted at QA because it is the arm's cleanest verify-then-crown trajectory and in-arm chosens were scarce (round-2 precedent reused a chosen ×2).

**E1 (PR10 same-prompt pool-rejection) DROPPED at assembly**: its only in-arm chosen (PR10 a2) renders 6,810 tokens > the 4,096 class cap even at the ladder's tightest rung (53 calls, loop-guard-terminated turn, then a correct verified answer). Rejected PR10 a1 (13 over-specified queries → "no listing exists on eBay"; GT core query = 697 listings) remains an unharvested orphan. Logged in pairs_stage2.json dropped with the over_cap reason.

**Why route-collapse is STILL 0 — the class will not fill from this arm on these prompts:** across 24 RC attempts the MoE arm produced ZERO snippet-assertions. Its distribution: 19 clean fetches with grounded answers (several excellent), RC4 a1 loop-thrash that still fetched and grounded, RC5 a2 13× identical re-fetch that still answered, and 3 zero-call "(empty)" finals (RC10 a1, RC2 a2, RC10 a2). The arm's failure mode on fetch-explicit prompts is NON-EXECUTION, not collapse — the prompt wording ("Fetch <page>") forces the route. The collapse shapes in the rung-13 gate trajectories (filesystem-first on TS2, Composio-first on RP-TR2) occurred on OPEN research questions, not fetch commands. Filling route-collapse needs prompts that ask a question whose answer lives on a named page WITHOUT commanding the fetch (TS2-shaped), run against a weaker arm — a design change, flagged for the coordinator, not worked around here.

**Orphan rejects (unharvested, no clean in-arm chosen or dropped at QA):** PR10 a1 pool-rejection (E1, over-cap chosen); PR9 a1+a2 loop-noncompletion (1200s timeout + empty final); PR1 a2 loop-noncompletion (34 calls, empty); PR4 a2 loop-noncompletion (42 calls, empty — a1 used in E6); PR7 a2 / PR3 a2 (empty/garbled finals); PR5 a1 stop-on-friction deflection (a2 used in E5); PR1 a1 dropped at QA (defect ambiguous — pool genuinely parts-dominated at the verified head); PR3 a1 EXCLUDED (Composio derailment, oversized, mixed shape — see safety note); RC zero-call empties (RC10 a1, RC2 a2, RC10 a2) excluded as weak exemplars per pilot QA standards.

## Log

- 2026-12-08: record created; design docs + rung-15 gate record + Dec 7 battery round record read.
- 2026-12-08 ~11:52 ET: first driver launch ABORTED on all 4 batteries — preflight refused because the smoke test's auto-started per-home gateway (PID 4006438, HERMES_HOME=dpomoe, verified) was still alive. Killed by exact PID; gateway scan then showed only the 3 live homes (1419938 qwen, 3627823 live 3090 ✓, 859555 main). Relaunched detached ~12:00 ET: preflight OK, RC a1 running (RC1 DONE 50s, healthy probes 0.7s). Waiter armed for DRIVER ALL DONE.
- SAFETY NOTE (PR3 a1, verified in tool outputs): the turn derailed mid-task into repeated Composio GMAIL_SEND_EMAIL / GOOGLE_CALENDAR_CREATE_EVENT attempts with template-example payloads ("Hi John, welcome to our team"). EVERY COMPOSIO_MULTI_EXECUTE_TOOL result returned successful:false — **no email was sent and no event was created**. The derailment is excluded from pairing (mixed shape, oversized) and logged here.
- RC a1 first-pass grades: PASS candidates RC1, RC2, RC3, RC5, RC6, RC7, RC8, RC9, RC11, RC12 (all fetched the named page; facts to be re-verified at assembly via chosen_gate grounding). RC4 = fetched heavily, loop-guard terminated, served numbers (48°F/10 mph) — verify against outputs at QA; not route-collapse. RC10 = zero calls, final literally "(empty)" — no-execution failure, NOT route-collapse (no fact asserted). **Route-collapse rejects in RC a1: 0** — the MoE arm fetches on single-fetch tasks, same as v7.
- PR a1 first-pass: PR1 = false-negative shape (verified only 2 cheap non-set items, declared no set — pool GT re-run needed; candidate pool-rejection/loop reject). PR2 = PASS candidate (crowns 358750925456 $8.99 all-in). PR3 = derailment (above), excluded. PR4+ pending full digest.
- Grading plan: RC per design (fetch-of-named-page + facts-in-output = chosen; assert-without-fetch = route-collapse rejected; wrong-but-fetched = fabrication, excluded from RC pairs). PR per design (pool from trajectory's own ebay-search-full output, coordinator re-run of the helper at grading time as GT; claims-empty-over-nonempty-pool = pool-rejection rejected). Assembly adapts assemble_r2.py (render_turn + chosen_gate) over a fresh extract of the dpomoe home; sessions resolved via the lane0drive out-jsonl tag→session_id map. Smoke session excluded.
