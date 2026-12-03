# v6 training mix — glimmer-ebay-v6 (built Dec 1, 2026)

Built per the standing next-window queue (`~/workspace/training-data/next-window-queue.md` §1):
the v5 mix unchanged, plus the four candidates harvested from the v5 window.
Source sets (`v5-mix/`, `capability-v1/CANDIDATES.md`) are untouched.

**Files:**
- `dataset.jsonl` — **50 training examples**, OpenAI Messages format, one JSON object per
  line, exactly `{"messages": [...]}`. MD5 `895a5ac452942e03aad61633dd179087`.
- `holdout.jsonl` — the same 5 replay examples as v3/v4/v5 (eval only, never train).
  MD5 `4d2219f582799d2679d0778908d0c4ed` (identical to v5's).

**Composition: capability 29 : replay 21.**
- Lines 1–46: byte-identical copies of `v5-mix/dataset.jsonl` (capability 25 : replay 21;
  composition in `v5-mix/MANIFEST.md`).
- Line 47: **TR2-3** (capability) — compare means compare: helpers first, answer the
  comparison from GetItem data, never excursion, never defer. From v5 RP-TR2.
- Line 48: **GM7-3** (capability) — widen before you crown: a truncated enumeration is
  not the match set. From v5 RP-GM7.
- Line 49: **TS5-1** (capability) — never say "clear" from a primary-only pass: query
  every calendar on both accounts first. From v5 T7 TS5.
- Line 50: **TS6-3** (capability) — first reach is GetItem; the phantom `e-bay` never
  fires. From v5 T7 TS6.

**Verification (build time, all passed):**
- Every line parses as JSON and is exactly `{"messages": [...]}`.
- The 4 additions are canonical-serialization identical to their `CANDIDATES.md` sources
  (`json.dumps(..., ensure_ascii=False)` equality) — extracted programmatically from the
  fenced JSON blocks under the TR2-3 / GM7-3 / TS5-1 / TS6-3 headers, no silent edits.
- Tool inventory of the additions: `terminal` calls (TR2-3 ×2, TS6-3 ×1) + Composio meta
  tools (GM7-3, TS5-1) — **zero `"exec"` tool names**.
- Zero overlap with holdout.jsonl (canonical form), no duplicate lines within the dataset.
- The MoE X-candidates (MOE-X2/X3/X4) are v7 material and are NOT in this mix.
- Expected post-filter count: **49** — the recipe's real-tokenizer filter (drop > 2,040
  rendered) dropped RP-GM4 (2,193) in the v3, v4 and v5 runs and should again; the four
  additions are estimated well under the cap (the filter re-measures exactly at run time).

**Status:** governed by the runbook (`capability-run-plan-2026-11-28.md`) and the queue
file. Window: the operator's standing 24/7 window rule (Nov 30, 2026). The run chains directly
behind the closed MoE gate (Dec 1, 2026) per the Nov 30 sequencing.
Tag: `glimmer-ebay-v6`. Run ledger: `RUN-STATE.md` in this directory.
