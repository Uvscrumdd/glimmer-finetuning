# v4 training mix — glimmer-ebay-v4 (built Nov 29, 2026, ~22:05 ET)

Built per the standing next-window queue (`~/workspace/training-data/next-window-queue.md` §1):
the v3 mix unchanged, plus the three candidates staged since the v3 window closed.
Source sets (`v3-mix/`, `capability-v1/CANDIDATES.md`) are untouched.

**Files:**
- `dataset.jsonl` — **42 training examples**, OpenAI Messages format, one JSON object per
  line, exactly `{"messages": [...]}`. MD5 `c4e5216885fe5d5dc44dfe15f1c315ea`.
- `holdout.jsonl` — the same 5 replay examples as v3 (eval only, never train).
  MD5 `4d2219f582799d2679d0778908d0c4ed`.

**Composition: capability 21 : replay 21.**
- Lines 1–39: byte-identical copies of `v3-mix/dataset.jsonl` (capability 18 : replay 21;
  composition and per-example counts in `v3-mix/MANIFEST.md`).
- Line 40: **TS4-1** (capability) — verification order under an unquotable #1.
  1,896 tok tiktoken / **1,849 real**.
- Line 41: **RP-2** (capability) — refusal-recovery: a policy refusal is final for that
  route; switch once to the sanctioned route and finish. 2,061 tok tiktoken / **2,008 real**.
- Line 42: **EX-1** (capability) — excursion + tool-naming discipline.
  1,961 tok tiktoken / **1,901 real**.

**Verification (build time, all passed):**
- Every line parses as JSON and is exactly `{"messages": [...]}`.
- The 3 additions are canonical-serialization identical to their `CANDIDATES.md` sources
  (`json.dumps(..., ensure_ascii=False)` equality) — no silent edits during the fold.
- Tool inventory: `terminal` (89 calls), Composio meta tools, `skill_view` — **zero
  `"exec"` tool names**.
- Zero overlap with holdout.jsonl (SHA-256), no duplicate lines within the dataset.
- Expected post-filter count: **41** — the recipe's real-tokenizer filter (drop > 2,040
  rendered) dropped RP-GM4 (2,193) in the v3 run and will again; all three additions
  measure ≤ 2,040 rendered on the same filter path and survive.

**Status:** governed by the runbook (`capability-run-plan-2026-11-28.md`) and the queue
file. Window: the operator's grant Nov 29, 2026, 21:50 ET → ~07:50 ET Nov 30. Tag:
`glimmer-ebay-v4`. Run ledger: `RUN-STATE.md` in this directory.
