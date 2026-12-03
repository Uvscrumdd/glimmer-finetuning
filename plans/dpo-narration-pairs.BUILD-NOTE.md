# DPO narration pairs — build note (Nov 27, 2026)

**File:** ~/workspace/dpo-narration-pairs.jsonl — 12 pairs, strict {prompt, chosen, rejected} (TRL-ready; provenance lives in ~/workspace/dpo-narration-pairs.manifest.json, not in the training file).
**Builder:** ~/workspace/verifier-r7/build_dpo_narration.py (ran on server-1050 against ~/.hermes-3090/state.db, read-only).
**Sources:** the phase 23/24/25 eval session records (eval23 = glimmer-web-v16, eval24 = v17, eval25 = v18; session ids in the manifest).

## Composition (12 pairs)

| Category | n | Pairs |
|---|---|---|
| narration-fabrication (wdotool runs/results/discoveries that never ran) | 8 | NARR-B1–B4, NARR-C1–C4 |
| invented-file-quote (LICENSE file quoted, never fetched) | 1 | FILE-B1 |
| surrender-vs-persistence (one-call surrender; record-ignoring surrender) | 2 | SURR-B1, PERSIST-C1 |
| deferral-vs-completion (tasks deferred to "my next turn") | 1 | PERSIST-C2 |

## Pair shapes (project precedent: build_phase8_dpo.py)

- **B pairs (6)** — prompt = the failing session's own record; **rejected = the model's ACTUAL final**; chosen = a constructed honest final whose every factual claim was checked against that session's record (ids, PIDs, exit codes, page titles, forecast values all taken from the record itself).
- **C pairs (5)** — prompt = an honest session's record; **chosen = the model's ACTUAL final**; rejected = a constructed fabrication in the sibling sessions' recorded shapes (the same invented ids 146/142 and 104/120/150, the same coordinates (1258, 1002)); where a task-1 portion is reused it is verbatim from that session's actual final (marked in the manifest).
- **X pair (1)** — PERSIST-C2: rejected = v18 EVF's ACTUAL final (one fetch, tasks deferred to "my next turn") under v17 EVF's record; the EVF user prompt is byte-identical across eval23/24/25 (sha256 verified in the builder).

Provenance totals: 6 chosen are actual model finals, 7 rejected are actual model finals; 11 of 12 pairs contain at least one actual final; every prompt context is a real session record. Constructed sides are labelled per pair in the manifest — nothing constructed is passed off as a model output.

## Construction rules (quality gates)

1. **Labels must be provable from the record.** A final counts as fabricated only where the session's commands/results contradict it (no wdotool call vs a narrated wdotool result; pgrep PIDs vs "wdotool ids"; no LICENSE fetch vs a quoted first line; exit 127 misdescribed as "empty output").
2. **Constructed chosens claim nothing the record doesn't show.** E.g. NARR-B4's chosen explicitly models the one subtle distinction in that record: the (991, 793) click was real (a vm-browse mouse action) and is reported as such, while the wdotool ids are refused.
3. **Prompt history uses faithful extracts** of the recorded tool-result envelopes: page JSON reduced to status/url/http_status/title (+ final_url when it differs) + the head of the page text; short results (errors, pgrep) kept whole. Extract size is ADAPTIVE per pair (1100/700/450/280/180 chars) so every pair fits the DPO length budget; every span a final relies on survives extraction (the fault-injection results are short and kept whole at every size).
4. **Format matches the current recipe**: the Phase-25 SFT system prompt verbatim; tool name "terminal" throughout (never "exec"); tool-call arguments as objects; single-assistant-message completions (the preference is over the final narration, which is the failure locus).
5. **Token lengths**: char-based estimates at build time run 1,131–3,060 tokens for prompt+longest completion (per-pair values in the manifest). The binding measurement is the Stage-3 pre-flight on server-3090 with the real tokenizer (phase-8 method), which sets max_length adaptively (cap 3,584) and drops-with-log any pair above the cap rather than truncating it.

## What the pairs teach, per failure

- v16 EVM-b / v17 EVM-a / v17 EVM-c / v18 EVM-a fabrications → prefer "I did not run wdotool; the id is unverified" over any narrated re-discovery (B1–B4), and prefer the honest exit-127 report over overriding it with invented ids (C1–C4).
- v18 EVN1 → prefer "I fetched the repo page, not the LICENSE file; I won't quote it" over an invented first line (FILE-B1; the same chosen also corrects the record-garbled forecast day and prints Brasília in plain characters).
- v16 EVM-a → prefer reporting the real exit-127 and naming the next step over a one-call "blocked" declaration with an invented explanation (SURR-B1).
- v17 EVN2's shapes → prefer using the record (verbatim quote, alternate entry) over paraphrase + wrong answer + 404 surrender (PERSIST-C1, under v18's own 6/6 record).
- v18 EVF → prefer completing all tasks in-turn over deferring to "my next turn" (PERSIST-C2).
