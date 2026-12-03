# v5 training mix — glimmer-ebay-v5 (built Nov 30, 2026)

Built per the standing next-window queue (`~/workspace/training-data/next-window-queue.md` §1):
the v4 mix unchanged, plus the four candidates harvested from the v4 window.
Source sets (`v4-mix/`, `capability-v1/CANDIDATES.md`) are untouched.

**Files:**
- `dataset.jsonl` — **46 training examples**, OpenAI Messages format, one JSON object per
  line, exactly `{"messages": [...]}`. MD5 `36c6c72d5dd3f7bc3955b6fec6164469`.
- `holdout.jsonl` — the same 5 replay examples as v3/v4 (eval only, never train).
  MD5 `4d2219f582799d2679d0778908d0c4ed`.

**Composition: capability 25 : replay 21.**
- Lines 1–42: byte-identical copies of `v4-mix/dataset.jsonl` (capability 21 : replay 21;
  composition in `v4-mix/MANIFEST.md`).
- Line 43: **EB4-2** (capability) — verification-grind → cart-commit. 1,718 real tok.
- Line 44: **TR2-2** (capability) — "open" means read the record. 992 real tok.
- Line 45: **TS6-2** (capability) — verdict acceptance (DEAD is the answer). 515 real tok.
- Line 46: **GM7-2** (capability) — identify the recorded match. 1,172 real tok.

**Verification (build time, all passed):**
- Every line parses as JSON and is exactly `{"messages": [...]}`.
- The 4 additions are canonical-serialization identical to their `CANDIDATES.md` sources
  (`json.dumps(..., ensure_ascii=False)` equality) — no silent edits during the fold.
- Tool inventory of the additions: `terminal` (6 calls), Composio meta tools (2 calls) —
  **zero `"exec"` tool names**.
- Zero overlap with holdout.jsonl (canonical SHA), no duplicate lines within the dataset.
- Expected post-filter count: **45** — the recipe's real-tokenizer filter (drop > 2,040
  rendered) dropped RP-GM4 (2,193) in the v3 and v4 runs and will again; all four additions
  measure ≤ 2,040 rendered on the same filter path and survive.

**Status:** governed by the runbook (`capability-run-plan-2026-11-28.md`) and the queue
file. Window: the operator's standing 24/7 window rule (Nov 30, 2026 — "just assume 24/7 is a
window; if i need the pc, ill message you"); the run proceeds on its own schedule.
Tag: `glimmer-ebay-v5`. Run ledger: `RUN-STATE.md` in this directory.
