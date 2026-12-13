# MoE Rung 24 Corpus — MANIFEST

Built 2026-12-13 (Phase 1 corpus build delegate). Builder:
`build_rung24.py` + `slices_rung24.py`. Filter: `filter_rung24.py`,
run on server-3090 in venv-moe (transformers 5.27.1, tokenizer from
`E:\glimmer-mvp\qwen36-base`), single WMI launch (PID 31196, RC=0),
guarded (python=0 / Ollama /api/ps empty / GPU 114 MiB 0% before the
launch; GPU release verified after: 114 MiB / 0%, python=0, /api/ps
empty). Training was NOT launched. server-1050 / live gateway untouched.

## ⚠ STOP FINDING — full schema does not fit seq 2048 for any Composio row

The full-schema measurement (below) is decisive: **the served
SEARCH+MULTI tool schemas alone render 2,989 tokens — ~950 tokens
over the 2,040 cap before the system prompt, the user turn, or a
single byte of evidence.** Every row whose tool set includes the
Composio meta-tools is mathematically unbuildable at seq 2048 with
full schemas, no matter how hard the evidence is truncated. This is
rung 20's schema floor, reproduced exactly on the new base:

- **Mail family: 19 rows in, 0 kept.** All of rung 23's GM7 slice
  (r23-a, 5/5 dropped) and all 5 new h-prefix long-prefix rows
  (fix #2 — this rung's headline slice) are unbuildable.
- **Calendar family: 22 in, 8 kept** — only the terminal/cal-all
  rows survive; every Composio-calendar row dropped (r23-f Composio
  half 3/3, new i-cal Composio half 3/3).
- Survivors are the terminal-only families: ebay 29/31, HA 6/6,
  other 17/20, and the protected terminal slices (TS4 crowns 5/5,
  TS2 5/5, EB4 r23-d 5/5 + new j-eb4 5/5, h-cart 3/3, i-cal cal-all
  half 3/3).

Per the build instruction, **no compact-schema fallback was taken.**
`dataset.jsonl` below is the honest full-schema output (60 rows),
but it is NOT a viable rung-24 corpus as specified: it contains zero
mail rows and zero Composio rows, so fixes (2) and (3) and the GM7
canary have no training mass. The decision this forces (seq length
is capped at 2048 by the recipe — NEVER 2304; a proven-faithful
schema equivalent; or a serve-time tool-subset argument) belongs to
the run-record review before any training launch. The numbers below
are the evidence for that decision.

## Full-schema source

`tool_defs.json` in this dir — the full Hermes tool definitions
(complete descriptions + complete parameters), copied from
`moe-rung20-build/tool_defs.json`; MD5 `47705a18e11f4daa06101762a6f8d397`,
byte-identical to `moe-rung6-build/tool_defs_real.json` (verified).
Rung 23's build dir held no local copy (its copy lived only in the
server-3090 staging dir); rung 23's filter used the same file but rendered
only a compact projection of it. Rung 24's `full_schema()` renders
each definition verbatim (name / description / parameters). All 10
tool names used by the corpus are present in the file. Parity render
path is identical to rung 23's filter: `AutoTokenizer` from the
qwen36-base + `tokenizer.apply_chat_template` (the base's own
`chat_template.jinja`, 8,057 chars); `parity.json` sample prefixes
show the full terminal description text in-render — the compact
render's empty `"description": ""` is gone.

## Token measurement FIRST (full-schema, untruncated, cap 2040)

- n=98: **min 1,253 / median 2,436 / mean 2,944.3 / max 7,197**;
  50 rows over cap before any truncation, 48 under.
- Schema-only token cost by tool set (probe render, tools block
  alone): SEARCH+MULTI **2,989**; SEARCH+WORKBENCH 3,193;
  SEARCH+MULTI+GET_TOOL_SCHEMAS 3,315; SEARCH+MULTI+WORKBENCH
  4,259; skills_list+SEARCH+GET+MULTI 3,392; 5-tool set 4,428;
  terminal+search_files 1,374; skill_view+terminal 1,028;
  terminal alone 847; skill_manage alone 1,127.
- Full detail (incl. per-row tokens): `filter_stats.json`
  (`pre_filter_distribution`).

## Corpus composition (unfiltered: 98 rows)

| Source | Group | Rows |
|---|---|---|
| rung-23 base mass (real corpus, re-rendered) | base | 43 |
| rung-23 slices: (a) GM7 / (b) TS4 / (c) TR2 / (d) EB4 / (e) TS2 / (f) first-family / (g) HA | r23-a…g | 5/5/5/5/5/6/5 = 36 |
| NEW (h-prefix) long-prefix continuations: complete-args continuation ×3, serve-from-evidence ×2 | h-prefix | 5 |
| NEW (h-cart) cart asks → ~/bin/ebay-cart FIRST, positive route only | h-cart | 3 |
| NEW (i-cal) calendar finishing: cal-all ×3 (incl. 1 honest not-found), Composio ×3 (incl. 1 honest not-found) | i-cal | 6 |
| NEW (j-eb4) getitem-confirm (shipping_known true, in-class, LIVE) before exactly one wrapper call | j-eb4 | 5 |
| **Total unfiltered** | | **98** (`dataset_unfiltered.jsonl`, MD5 063b5f7086a02ac534ba4db19580adae) |

Inherited rung-23 corpus taken verbatim from
`moe-rung23-build/dataset_unfiltered.jsonl` (MD5 asserted
d75aef92e4978ade58d87cb4980378d9). Protected shapes ride unchanged:
TS2 slice (e), TS4 crown slice (b), EB4 slice (d), GM2-family mail
landings in base.

## Assertions (build_rung24.py — ALL PASS, printed)

- forbidden tool names nowhere (ha-play / ebay-mouse-buy / e-bay /
  ha-list-*): PASS (0)
- `--allow-bedroom` nowhere, curl/wget nowhere, no `"exec"` tool
  name: PASS
- norm()/FROZEN overlap: **0**; holdout canonical+prompt overlap:
  **0**; duplicate rows: **0**
- tools field == first-appearance call order, every row; system
  prompt identical across all rows: PASS
- New-slice structural: h-cart rows open with ~/bin/ebay-cart and
  use no Composio; j-eb4 rows have getitem before exactly one
  wrapper call; i-cal rows never open with execute_code: PASS
- Tool census: terminal 193, MULTI 63, SEARCH 37, WORKBENCH 9,
  GET_TOOL_SCHEMAS 5, skill_view 2, memory 1, skills_list 1,
  search_files 1, skill_manage 1.

## Token filter (full schema, evidence truncation only, cap 2040)

- Input 98 → **kept 60** (48 clean + 12 evidence-truncated, all 12
  in base terminal rows) / **dropped 38**.
- Per family kept/total: ebay 29/31, calendar 8/22, HA 6/6,
  **mail 0/19**, other 17/20.
- Per group kept/total: base 21/43, r23-a 0/5, r23-b 5/5, r23-c
  5/5, r23-d 5/5, r23-e 5/5, r23-f 3/6, r23-g 5/5, h-prefix 0/5,
  h-cart 3/3, i-cal 3/6, j-eb4 5/5.
- 34 of the 38 drops are schema-floor drops (schema alone ≥2,989
  tok; tokens-after-all-stages 3,506–5,665). The other 4 are
  terminal-only evidence-heavy base rows (rows 22, 23, 36, 38)
  still at 2,077–2,623 tok after every truncation stage.
- Truncation stages (evidence only, schema never touched):
  progressive tool-result elision (2000→300 char targets), middle
  tool-result collapse, tool_call argument elision, 120-char
  content floor. Full per-row detail: `filter_stats.json`.

## Final dataset (as filtered — see STOP FINDING above)

- **Path: `~/workspace/training-data/moe-rung24-build/dataset.jsonl`**
- **Rows: 60** — **MD5: 3b33c99374a52a67a20e8bb6056b94ca**
- Supporting files in this dir: `build_rung24.py`,
  `slices_rung24.py`, `filter_rung24.py`, `tool_defs.json`,
  `frozen_prompts.txt`, `groups.json`, `build_stats.json`,
  `filter_stats.json`, `parity.json`, `dataset_unfiltered.jsonl`
  (98 rows).
- server-3090 staging copy: `E:\glimmer-mvp\rung24-build\` (filter inputs +
  outputs; the local `dataset.jsonl` was copied back from there and
  MD5-matches).
- Dose note for the review: at the Phase 0 decision (2 epochs,
  LR 5e-5, batch 1 × accum 8), 60 kept rows would be
  2 × ceil(60/8) = 16 steps — but training on this filtered set is
  NOT recommended (see STOP FINDING); the dose decision should be
  revisited alongside the schema decision, not executed against
  this dataset.

## Phase 1b — served-schema measurement + corpus rebuild v2 (2026-12-13)

Built per the run-record Phase 1b DECISION. New files: `build_rung24_v2.py`,
`filter_rung24_v2.py`, `dataset_v2_unfiltered.jsonl`, `dataset_v2.jsonl`,
`served_tool_defs.json`, `mcp_schema_cache_live.json` (evidence copy),
`served_schema_report.json`, `filter_stats_v2.json`, `build_stats_v2.json`,
`parity_v2.json`, `filter_v2.log`. Phase 1's `dataset.jsonl` (60 rows) is
untouched and stays as the honest full-schema artifact. Training NOT launched.

### Step 1 — the ACTUALLY SERVED schemas (found, not assumed)

Source: `~/.hermes-3090/cache/mcp_schema_cache.json` on server-1050 (the live
home's MCP schema cache — the definitions Hermes 0.22.7 fetches from the
Composio MCP server and serves to the model), written 2026-12-06,
fingerprint `fb4ed4b5effeda83`. The SAME fingerprint + 12 tools appear in
all 10 eval-home caches (v3eval…v20eval, qweneval), so the served set is
uniform across live and eval. (The rung-23 gate jsonls in `~/rung23_gate/`
record messages only, no tool definitions; the live home's Nov 20–21
request dumps predate the Nov 27 Composio connect and contain no Composio
tools.) Native-tool cross-check: the terminal description in the
hermes-agent source on server-1050 (`tools/terminal_tool.py`,
TERMINAL_TOOL_DESCRIPTION) is byte-identical to tool_defs.json
(MD5 `ede079c89a24fed037ec0f13aad7f83f` both sides).

Diff vs `moe-rung20-build/tool_defs.json`:
- All 12 Composio **descriptions byte-identical** (incl. SEARCH 4,647
  chars, MULTI 2,134, WORKBENCH 3,557, GET_TOOL_SCHEMAS 263).
- **Parameters semantically identical**: flattened comparison shows the
  same key sets and 0 value diffs for every tool; SEARCH / MULTI /
  MANAGE_SKILL differ only in JSON serialization (16 whitespace chars).
- Verdict: the rung-20 file IS the served text. The Phase 1 floor was
  real, not a stale-file artifact.

Served token costs (qwen36-base tokenizer, Phase 1 probe method, server-3090
venv-moe, single guarded WMI launch PID 9468; guards clean before,
GPU release verified after: 114 MiB / 0%, python 0, /api/ps empty):
SEARCH 1,925; MULTI 1,265; WORKBENCH 1,471; GET_TOOL_SCHEMAS 525;
terminal 847; memory 805; search_files 724; skill_manage 1,127;
skill_view 378; skills_list 274. **SEARCH+MULTI pair = 2,993 tokens**
(Phase 1 measured 2,989 from the rung-20 serialization — a 4-token
serialization delta; the pair still exceeds the 2,040 cap by ~950
before any message text).

### Step 2 — rebuild v2 (called-tool subsetting + segment last resort)

Render path: per-row CALLED-TOOL SUBSETTING — full verbatim served
schemas (`served_tool_defs.json`: Composio entries verbatim from the
cache, native entries from tool_defs.json) only for tools the row
actually calls. On the 98 unfiltered rows the subset is a documented
no-op (Phase 1's build already stored called-order tools;
`dataset_v2_unfiltered.jsonl` MD5 = Phase 1 unfiltered MD5
063b5f7086a02ac534ba4db19580adae) — subsetting bites at filter time,
when segmentation drops an exchange and the subset is recomputed from
the surviving calls. Filter order: (a) evidence truncation (Phase 1
stages, schema never touched); (b) LAST RESORT turn-segment
truncation — corpus rows are single-user-turn, so the segment
boundary is the tool exchange: drop the earliest
assistant(tool_calls)+tool exchange(s), keeping system + user + a
contiguous suffix of the arc through the served final, evidence
stages re-run per segment. Every segmented row recorded in
`filter_stats_v2.json` (`segmented_detail`).

Result: 98 → **kept 89** (48 clean + 12 evidence-truncated +
29 segmented) / **dropped 9**.
- Per family kept/total: ebay 30/31, calendar 18/22, HA 6/6,
  **mail 15/19** (Phase 1: 0/19), other 20/20.
- Per group kept/total: base 34/43, r23-a **5/5**, r23-b 5/5,
  r23-c 5/5, r23-d 5/5, r23-e 5/5, r23-f 6/6, r23-g 5/5,
  h-prefix **5/5**, h-cart 3/3, i-cal 6/6, j-eb4 5/5.
- Segmented (29): all 5 r23-a (GM7) and all 5 h-prefix rows kept as
  MULTI-only segments (SEARCH exchange dropped; both MULTI
  exchanges survive in the h-prefix rows); r23-f Composio 3/3 and
  i-cal Composio 3/3 likewise; 13 base rows (incl. 3 terminal-only
  evidence-heavy rows Phase 1 dropped). Segmented finals land
  1,696–2,030 tokens.
- Dropped (9, all base): rows 10, 12, 24, 29, 31, 32, 34, 35, 40 —
  still 2,079–2,830 tokens with a single exchange left (the
  surviving exchange carries WORKBENCH 1,471 or a GET+MULTI schema
  set plus a heavy final). No compact/description-stripping fallback
  was taken for them.
- **STOP RULE NOT TRIGGERED**: mail 15/19 (not at/near 0), GM7
  r23-a 5/5, h-prefix 5/5. Fixes (2)/(3) and the GM7 canary have
  training mass in v2; protected masses intact (TS2 5/5, TS4 5/5,
  EB4 r23-d 5/5 + j-eb4 5/5, h-cart 3/3).
- Assertions on the FINAL dataset_v2 (re-run locally): forbidden
  names 0 (incl. ha-list), --allow-bedroom 0, frozen overlap 0,
  holdout prompt+canonical overlap 0, duplicates 0, tools ==
  called-tools in every row, system/user/served-final structure
  intact in every row, all rows ≤ 2,040 tokens (max 2,030).
- **Final dataset: `dataset_v2.jsonl` — 89 rows, MD5
  fa5c6630eb5f0a74a03c4f753add9173.** server-3090 staging copy:
  `E:\glimmer-mvp\rung24-build-v2\`.
- Dose arithmetic for the Phase 2 revisit: at the Phase 0 decision
  (2 epochs, LR 5e-5, batch 1 × accum 8), N=89 → 2 × ceil(89/8) =
  24 steps at half of rung 23's LR (rung 23: 30 steps at 1e-4) —
  inside the Phase 0 envelope; the explicit revisit still belongs
  to the Phase 2 deep-think.
- Caveat recorded for Phase 2: 29/89 rows are segmented — the model
  sees MULTI calls without a preceding SEARCH exchange in those
  rows. That is the faithful remainder under the seq-2048 cap (the
  alternative was zero Composio mass), but the Phase 2 deep-think
  should weigh it explicitly.
