# Rung-4 corpus — MoE track (built Dec 3, 2026)

**File:** `dataset.jsonl` — **218 examples** (pre-filter), MD5
`a6160e4218e0d9b5568824f44bc6666a`. Builder: `build_rung4.py` (rerunnable).
Format: `{"messages": [...]}` OpenAI Messages, canonical lane2/v5 system
prompt on every row, `terminal` tool naming throughout (zero `exec`).
Proxy tokens (chars/3.4): median 1062, p90 1951, 203/218 ≤ 2040 — the
real Qwen3-tokenizer filter (cap 2040) runs at training time and is
authoritative; projected kept ≈ 195–205 (≈ rung 3's 179, at a far
higher targeted share).

## Composition (targeted = 78%)
| Slice | n | What it is |
|---|---|---|
| br_inj | 26 | Block-response by injection into clean banked trajectories: a call repeats (identical results), the next attempt returns the breaker-v2 BLOCK message verbatim, the assistant pivots to the host's own next call and completes |
| br_ans | 10 | Single-call hosts: evidence complete, repeat blocked, assistant answers from the evidence already held |
| br_hand | 20 | Hand-built storm shapes (skill-patch detour, wrapper ok:false re-invoke, skills_list cycle, find loop, browse rotation, Gmail arg-thrash, execute_code monolith, primary-only calendar list, getitem repeat, search repeat) ×2 surfaces each: block → visible pivot → completion |
| br_term | 12 | Storm → blocks 1–4 → TURN ENDED (per-signature, n=5) → final answer written from evidence already gathered (incl. 2 honest partials that state what could not be verified) |
| v9_* targeted | 54 | Dense v9 mix's targeted rows: CS compaction-survival 7, GM7 message-type 7, TS2 variant sums 4, ITM 5, P5 5, F 4, C 5, H 5, EB4 discipline 6, CROWN 5, TR2 1 (classified by content markers; 2 v9 rows dropped — their prompts match frozen RP holdout prompts under this builder's normalization) |
| hb_commit_r3 + hb_commit_new | 10 + 6 | Dated-set commitment / anti-denial (rung-3 carry-forward) + new message-type decoys (return label, refund, shipped-vs-confirmation, delivery-ask reverse, statement/bill dated sets) |
| hb_loopbreak_r3 | 21 | Rung-3 natural loop-break slice (identical result ×2 → named repetition → different call), carried forward |
| hb_namedisc_r3 + new | 8 + 4 | Verbatim name discipline (rung-3) + rung 3's own phantom residuals (ha-play-status, calendars.py, ha-schedule, ebay_search_full.py → canonical helpers) |
| protect_lean + v9_protect | 40 + 7 | SHORT banked trajectories only (≤26 messages, ≤1700 proxy), bucket-balanced — rung 3's 195-row long-trajectory protect mass deliberately NOT repeated (dilution/persistence suspect) |

## Design notes
- The block/terminate texts in every br_* row are the breaker v2's exact
  emitted strings (`breaker_messages.json`, extracted from the rung4eval
  plugin copy at build time): block counts render as the guard renders
  them; termination rows use the per-signature path (5th blocked attempt
  returns TURN ENDED with n=5), consistent with the v2 rules.
- Injection shape: 3 executions of the target call (compressed result
  copies), blocked 4th attempt (a 5th in the two-block third of rows),
  then the host's untouched continuation. Compressed copies keep rows
  under the token cap; the pivot and final are the host's own.
- Hygiene (asserted in the builder): RP-holdout overlap ZERO on every
  row; the dead `ebay_getitem_batch` string survives only in the one
  designed rung-3 ND recovery row (never in a successful call); zero
  `--allow-bedroom`; every row ends in a non-empty assistant answer;
  exact duplicates dropped by canon hash.
- T7 prompts: banked/v9 rows may carry T7-verbatim user prompts from
  genuine live trajectories — the standing house rule, identical to
  rungs 2–3 (holdout exclusion is the prompt filter; eval-battery
  sessions are never harvested). Hand-built rows use no frozen prompt
  verbatim.
