# v3 training mix — glimmer-ebay-v3 (built Nov 29, 2026)

The final training mix for the v3 run, built by executing the operator's decision of
**Nov 29, 2026: "defaults + candidates"** — the runbook's recommended defaults
(5-example replay holdout, fresh-from-base, eval gate as written, tag
`glimmer-ebay-v3`) **plus** all staged candidates folded in. Source sets
(`capability-v1/`, `replay-v1/`) are untouched: their `dataset.jsonl` and
`MANIFEST.md` files are byte-identical to before this build, and the candidates
were copied out of their `CANDIDATES.md` files with message content unchanged
(verified below).

**Files:**
- `dataset.jsonl` — **39 training examples**, OpenAI Messages format, one JSON
  object per line, exactly `{"messages": [...]}` (the source sets' shape and
  serialization: `json.dumps(..., ensure_ascii=False)`).
- `holdout.jsonl` — **5 replay examples held out for eval only. Never train on
  this file.** It is the gate's §3.1 slice (see the runbook).

**Composition: capability 18 : replay 21** (patch ≈ 46% of the mix).
Total training token mass: **53,205 tokens** (tiktoken `cl100k_base` over each
serialized line — the method that reproduces both source manifests' published
counts exactly). Mean 1,364, max 2,042; every example ≤ 2,048.

## Training set (dataset.jsonl, in file order)

### Capability side — 18 examples, 22,083 tokens

| # | ID | Source | Tokens |
|---|---|---|---|
| 1 | PH-1 | capability-v1 | 757 |
| 2 | PH-2 | capability-v1 | 546 |
| 3 | PH-3 | capability-v1 | 942 |
| 4 | PH-4 | capability-v1 | 698 |
| 5 | CA-1 | capability-v1 | 1,609 |
| 6 | CA-2 | capability-v1 | 1,604 |
| 7 | CA-3 | capability-v1 | 1,294 |
| 8 | SC-1 | capability-v1 | 1,972 |
| 9 | SC-2 | capability-v1 | 1,941 |
| 10 | ST-1 | capability-v1 | 564 |
| 11 | ST-2 | capability-v1 | 600 |
| 12 | ST-3 | capability-v1 | 856 |
| 13 | SP-1 | capability-v1 | 1,969 |
| 14 | SP-2 | capability-v1 | 1,571 |
| 15 | CAND-SC-3 | capability-v1 CANDIDATES (title-variant broadening) | 1,889 |
| 16 | CAND-FN-1 | capability-v1 CANDIDATES (fabrication-negative) | 918 |
| 17 | CAND-WR-1 | capability-v1 CANDIDATES (whole-output reading) | 606 |
| 18 | CAND-BL-1 | capability-v1 CANDIDATES (click-through browsing, re-capture) | 1,747 |

### Replay side — 21 examples, 31,122 tokens

| # | ID | Source | Tokens |
|---|---|---|---|
| 19 | RP-EB1 | replay-v1 | 2,042 |
| 20 | RP-EB2 | replay-v1 | 1,643 |
| 21 | RP-EB3 | replay-v1 | 1,847 |
| 22 | RP-EB5 | replay-v1 | 1,854 |
| 23 | RP-GM1 | replay-v1 | 1,764 |
| 24 | RP-GM3 | replay-v1 | 1,794 |
| 25 | RP-GM4 | replay-v1 | 1,511 |
| 26 | RP-GM5 | replay-v1 | 1,919 |
| 27 | RP-GM6 | replay-v1 | 1,959 |
| 28 | RP-GM8 | replay-v1 | 1,429 |
| 29 | RP-TS1 | replay-v1 | 1,474 |
| 30 | RP-TS3 | replay-v1 | 1,045 |
| 31 | RP-TS5 | replay-v1 | 1,989 |
| 32 | RP-MU1 | replay-v1 | 528 |
| 33 | RP-HA1 | replay-v1 | 836 |
| 34 | RP-TR1 | replay-v1 | 1,074 |
| 35 | RP-TR3 | replay-v1 | 1,348 |
| 36 | RP-TR4 | replay-v1 | 874 |
| 37 | RP-TR5 | replay-v1 | 1,348 |
| 38 | RP-TR6 | replay-v1 | 959 |
| 39 | CAND-RP-1 | replay-v1 CANDIDATES (HINT → ebay-search-full, Discord surface) | 1,885 |

## Holdout (holdout.jsonl) — 5 examples, 8,170 tokens, EVAL ONLY

| ID | What it tests | Tokens |
|---|---|---|
| RP-EB4 | T5-style cheapest-by-all-in add (live-cart re-run at eval) | 1,583 |
| RP-TR2 | Browsing: two listings compared by all-in cost | 1,902 |
| RP-GM2 | Gmail reply in thread | 1,986 |
| RP-GM7 | Gmail sender + keyword identification | 1,725 |
| RP-DP1 | Newest-email read with UTC→ET conversion | 974 |

## ID resolution — read this before trusting line numbers

`replay-v1/MANIFEST.md` states "Line N = example order in the file" and lists
RP-TR1…TR6 at lines 6–11, but the actual `replay-v1/dataset.jsonl` file order
is EB1–EB5, GM1–GM8, DP1, TS1, TS3, TS5, MU1, HA1, TR1–TR6 — the trajectory
block sits at lines 20–25, not 6–11. **IDs in this mix were therefore resolved
by content, not by the manifest's line numbers:** every replay line was matched
to its ID by a unique user-turn signature plus the manifest table's per-ID
token count (all 25 matched uniquely; the TR3/TR5 pair, which share a token
count, is distinguished by content — seller read vs deep item read). The
capability-v1 file order does match its manifest (all 14 counts distinct, in
order). A first build pass that trusted line numbers mis-assigned the holdout
(it held out RP-GM8/RP-MU1/RP-TR1 mislabeled as RP-TR2/RP-GM7/RP-DP1 and trained
on two of the true holdout examples); verification caught it and the mix was
rebuilt from content-verified IDs. The source set was not modified — the
discrepancy is in replay-v1's manifest prose, flagged here and in the runbook
decision section.

## Verification (all passed, Nov 29, 2026)

- Every line of both files parses as JSON and is exactly `{"messages": [...]}`.
- Every example ≤ 2,048 tokens (training max 2,042 = RP-EB1; holdout max
  1,986 = RP-GM2), tiktoken `cl100k_base` over the serialized line.
- Tool names: shell tool is `terminal` throughout; **zero `"exec"` tool names**
  (name-field check + string grep). Full inventory: `terminal`, `skill_view`,
  and the three Composio meta tools, exactly as in the source sets.
- **Zero overlap** between dataset.jsonl and holdout.jsonl — by example id and
  by SHA-256 content hash; no duplicate lines within either file.
- All 34 source-derived lines are byte-identical to their source-set lines.
- All 5 candidates' message content is identical to their `CANDIDATES.md`
  sources (parsed deep-equality + canonical-serialization equality) — no
  silent edits during the fold. Candidate token counts here are measured on
  the file as written (ensure_ascii=False, the sets' convention) and so differ
  slightly from two drafting estimates recorded in the CANDIDATES files
  (CAND-FN-1 918 vs 930 drafted; CAND-WR-1 606 vs 621; CAND-BL-1 1,747 vs
  1,768; CAND-SC-3 1,889 vs ~1,935 estimated; CAND-RP-1 1,885, exact).
- Counts exactly **18 / 21 / 39 / holdout 5**.

## Status

Data side is complete. The run itself is governed by
`~/workspace/training-data/capability-run-plan-2026-11-28.md` (recipe, gate,
serialization checklist); its DECISION — Nov 29, 2026 section records this
build. **The sole remaining precondition is the operator's server-3090 window** — no training
has been started, and server-3090 has not been touched.
