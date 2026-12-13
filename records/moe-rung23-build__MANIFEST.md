# MoE Rung 23 Corpus — MANIFEST

Built 2026-12-12 (Phase 1 corpus build delegate). Builder:
`build_rung23.py` (cloned/adapted from `moe-rung20-build/build_rung20.py`)
+ `slices_rung23.py` (harvest slices). Filter: `filter_rung23.py`, run on
server-3090 in venv-moe (transformers 5.27.1, tokenizer from
`E:\glimmer-mvp\qwen36-base`), single WMI launches, guarded
(python=0 / Ollama /api/ps empty before each launch; GPU release
verified after: 283 MiB / 0%, python=0, /api/ps empty).

## Sources

| Source | Rows | MD5 |
|---|---|---|
| `../v7-mix/dataset.jsonl` | 50 | bbaa0fa186b52cbe9dc720702e5729b4 (asserted) |
| `../lane2-corpus/dataset.jsonl` | 129 | 01b46a3e3c9a4d096ca4df829b55197e |
| `../v7-mix/holdout.jsonl` (exclusion reference only) | — | — |
| `frozen_prompts.txt` (copied from rung-20 build) | 19 prompts | — |

Union pool after canonical-messages dedupe: **144 unique rows**.

## Base exclusions (rung-20 rules, in order)

- forbidden_name (ha-play / ebay-mouse-buy / e-bay anywhere): **53**
- curl_wget: **8**
- frozen_prompt overlap: **40**
- allow_bedroom: 0, holdout_overlap: 0 (not reached / none)
- **Base kept: 43 rows** (lane2 27, v7 16) — identical kept count to rung 20.

## Harvest slices (fresh prompts, corrected continuations)

| Slice | Target | Rows |
|---|---|---|
| (a) | GM7 commitment — name the order-confirmation, explicitly pass over the delivery notice | 5 |
| (b) | TS4 crowning — cheapest VERIFIED all-in wins; shipping > item price disqualifies a 'cheapest' claim | 5 |
| (c) | TR2 variant-pair validity — both titles must match 6ft braided USB-C-to-C before ranking | 5 |
| (d) | EB4 pick-verification BEFORE wrapper — getitem shipping_known true required, one wrapper call, report RESULT | 5 |
| (e) | TS2 source quality — verify band count / correct variant spec page before summing, serve computed sum as headline | 5 |
| (f) | First-family discipline — TS5 cal-all first (3), TS8 Composio calendar first (3); no execute_code anywhere in the slice | 6 |
| (g) | Phantom hygiene — HA state via ~/bin/ha-state <zone> verbatim first, positive route only | 5 |
| **Total slices** | | **36** |

Unfiltered corpus: **79 rows** (43 base + 36 slices),
`dataset_unfiltered.jsonl`, MD5 d75aef92e4978ade58d87cb4980378d9.

## Assertions (build_rung23.py — ALL PASS, printed)

- forbidden names nowhere in the full corpus (incl. slices): PASS (0)
- `--allow-bedroom` nowhere: PASS
- curl/wget nowhere: PASS
- no `"exec"` tool name (execute_code string excluded from the check as in rung 20; slice (f) first-call != execute_code asserted separately): PASS
- frozen-prompt overlap: **0**; holdout canonical+prompt overlap: **0**
- duplicate rows: **0**
- tools field == tool names in first-appearance call order, every row: PASS
- system prompt identical across all rows: PASS
- Tool census: terminal 167, COMPOSIO_MULTI_EXECUTE_TOOL 52,
  COMPOSIO_SEARCH_TOOLS 29, COMPOSIO_REMOTE_WORKBENCH 9,
  COMPOSIO_GET_TOOL_SCHEMAS 5, skill_view 2, memory 1, skills_list 1,
  search_files 1, skill_manage 1.

## Schema-floor decision (recorded in the rung-23 run record, Phase 1 deep-think)

Dataset rows keep the rung-20 shape (tools = list of tool names). The
COMPACT tool schema (name + argument names/types, empty description, no
long descriptions) is applied at token-filter/render time in
`filter_rung23.py`, using `tool_defs.json` (copied from the rung-20
build) for argument names/types. This is the fix for rung 20's schema
floor, which dropped 18 multi-Composio rows whose full tool definitions
alone rendered 3,000–4,500 tokens.

## Token filter (Lever B clone + compact schema, cap 2040, seq 2048)

- Input: 79 rows
- **Kept: 78** (52 clean + 26 evidence-truncated)
- **Dropped: 1** — row 24 (mail family, "Search my Gmail for emails from
  Zillow…"), still 2,119 tok after all truncation stages. Compare
  rung 20: 43 → 24 kept, 19 dropped (18 to the schema floor). The
  compact schema recovered the mail/calendar families.
- Per-family kept / total: ebay 23/23, calendar 16/16, HA 6/6,
  mail 13/14, other 20/20.
- Truncation stages: progressive tool-result elision (2000→300 char
  targets), middle tool-result collapse, tool_call argument elision,
  120-char content floor; drop only if still over cap after all stages.
- Full detail: `filter_stats.json`.

## Template parity proof

- Render path: `AutoTokenizer.from_pretrained(E:\glimmer-mvp\qwen36-base)`
  + `tokenizer.apply_chat_template(...)` — the base's own
  `chat_template.jinja` (8,057 chars, verified present at staging).
  The old rung-20 `render_served.py` (qwen3moe template) was NOT used.
- 3 sample rows rendered (full detail in `parity.json`):
  row 0: 3,192 chars / 840 tok; row 39: 8,468 chars / 2,209 tok
  (pre-truncation); row 78: 2,978 chars / 719 tok.
- Rendered prefix of row 0 (verbatim):
  `<|im_start|>system\n# Tools\n\nYou have access to the following functions:\n\n<tools>\n{"type": "function", "function": {"name": "terminal", "description": "", "parameters": {"type": "object", "properties": {"background": {"type": "boolean"}, "command": {"type": "string"}, ...`
  — compact schema confirmed in the render (empty description,
  argument names/types only).

## Final dataset

- **Path: `~/workspace/training-data/moe-rung23-build/dataset.jsonl`**
- **Rows: 78**
- **MD5: 2b2c8af9f8ede0a802a2654da72dab64**
- Supporting files in this dir: `build_rung23.py`, `slices_rung23.py`,
  `filter_rung23.py`, `dataset_unfiltered.jsonl` (79 rows),
  `build_stats.json`, `filter_stats.json`, `parity.json`,
  `frozen_prompts.txt`.
- server-3090 staging copy: `E:\glimmer-mvp\rung23-build\` (filter inputs +
  outputs; the local `dataset.jsonl` above was copied back from there
  and is the canonical filtered file).
- Training was NOT launched. server-1050 / live gateway untouched.
