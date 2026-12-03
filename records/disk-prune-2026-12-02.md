# Disk Prune — 2026-12-02

the operator's instruction (Dec 2, 2026): "Prune the hard drives, if Moe isn't needed anymore + anything else that's just taking up space."
MoE parked for real Dec 1, 2026 (track closed). Dense candidate program closed (v3–v6 gated and lost; v2 stays live).

## Phase 1 — Inventory

### This VM (disk 250G, 144G avail before)
- `~/workspace/qwen3-sft/` = **156G** — the MoE tree, essentially the whole prune target:
  - `base.Q4_K_M.gguf` 18G (MoE base GGUF, Qwen3-30B-A3B Q4)
  - `m3-v6mix/` 35G (merged M3 output: base.Q4_K_M.gguf 18.5G + parts/ ~17G + adapter/)
  - `fullmix-4096/` 35G (merged MoE output: base.Q4_K_M.gguf 18.5G + parts/ ~17G + adapter/)
  - `parts/` 18G (split GGUF parts, part-00…06)
  - `chunks-m1/` `chunks-m2/` `chunks-m3/` 18G each (split chunks of the M1/M2/M3 GGUFs)
  - `adapter/` 67M (MoE adapter_model.safetensors 53M + tokenizer files)
  - Remainder is small text: scripts, .jsonl training data, logs, MOE-GATE-STATE.md, moe-format-diagnostic — **history, kept**.
- Rest of workspace is small (next largest: avatars 38M).

### server-3090 (C: 94.3G free, D: 102.2G free, E: 93.6G free before)
- Ollama tags: glimmer-ebay-v3 20G, glimmer-ebay-v5 20G, glimmer-ebay-v6 20G (**dead candidates → delete**); NO v4 tag present; NO M1/M2/M3 MoE tags exist (MoE candidates were GGUF files, held on this VM).
- Keep: glimmer-ebay-v2 20G (live), muse-glimmer:30b-q4_K_M 18G (base), qwen2.5:32b-instruct-q4_K_M 19G, qwen3:30b-a3b-q4_k_M 18G (stock Ollama pull from ~4 weeks ago, predates the Nov 30 pod work — the operator's base install, not a candidate build), qwen3.6:27b 17G (all the operator's personal models).
- `E:\glimmer-mvp\base` 56.5G — KEEP (protected). `output-v2` 19.8G — KEEP (protected). All `output-*` adapter dirs (~35G total: web-v1…v19, capability-v1/v4/v5/v6, dpo/soup variants) — these are the phase adapters, **protected by the never-delete list**; kept.
- `output-qwen3-sft` ~0G (MoE output dir on server-3090 is empty of weight). `venv` 5.35G — training venv, not a model artifact; listed for the operator's word, not deleted.

### server-1050 (disk 98G, 44G avail before)
- Eval homes `~/.hermes-3090-m1eval/m2eval/m3eval` ≈ 460M each — small; **kept whole** (m2eval state.db is Dec 1 incident evidence).
- No MoE GGUF copies on server-1050. Only large GGUFs in home are the operator's personal LM Studio models (Hermes-3-Llama-3.1-8B Q4_K_M, Qwen3-4B-Cybersecurity Q4_K_M) — not MoE, kept.
- Nothing on server-1050 falls in a delete category.

## Phase 2 — Deletions

### This VM — 132 weight files, 155.7G logical, deleted from `~/workspace/qwen3-sft/`
- `base.Q4_K_M.gguf` (18G) + `m3-v6mix/base.Q4_K_M.gguf` (18.5G) + `fullmix-4096/base.Q4_K_M.gguf` (18.5G)
- All split parts: `parts/part-00…06`, `m3-v6mix/parts/`, `fullmix-4096/parts/` (~17–18G each set)
- All split chunks: `chunks-m1/`, `chunks-m2/`, `chunks-m3/` (18G each; dirs removed once empty)
- Adapter weights: `adapter/adapter_model.safetensors` + the copies in `m3-v6mix/adapter/` and `fullmix-4096/adapter/` (52M each)
- Kept in place: every small text file — scripts, training .jsonl, logs, sha256 files, MOE-GATE-STATE.md, the format diagnostic, tokenizer/config files. Tree is now 301M of records.

### server-3090 — `ollama rm`
- `glimmer-ebay-v3` (20G), `glimmer-ebay-v5` (20G), `glimmer-ebay-v6` (20G) — all deleted. No v4 tag existed. No MoE Ollama tags existed to remove.

### server-1050
- Nothing deleted (nothing in a delete category; eval homes protected).

## Phase 3 — Verification

- **This VM:** `qwen3-sft` 156G → 301M. Disk free **144G → 234G (+90G physical)**. Logical deleted total was 155.7G; the smaller physical gain is shared/reflink extents among the GGUF copies and their parts — df is the ground truth.
- **server-3090:** C: free **94.3G → 145.2G (+50.9G)**; D: 102.2G and E: 93.6G unchanged. `ollama list` after = exactly the keep set: glimmer-ebay-v2 (live), muse-glimmer base, qwen2.5:32b, qwen3:30b-a3b (stock, kept), qwen3.6:27b. `/api/ps` = no models loaded.
- **server-1050:** disk unchanged (44G avail). Live gateway PID 2559049 running, Discord connected — never touched. Eval homes intact (463M/460M/456M).

## Kept — ambiguous provenance (per rule: keep + list)
- server-3090 `qwen3:30b-a3b-q4_k_M` Ollama tag (18G): standard library naming, pulled ~4 weeks ago, predates the Nov 30 MoE pod production; treated as the operator's stock base install, not a candidate build.

## Other dead-looking weight — NOT deleted, for the operator's word
- server-3090 `E:\glimmer-mvp\venv` — 5.35G training virtualenv; the training program is closed, but it's tooling, not a model artifact.
- server-3090 `E:\glimmer-mvp\output-*` adapter dirs — ~35G total across web-v1…v19 / capability / dpo / soup outputs. Currently protected by the never-delete rule for phase adapters (output-capability-v5's adapter was the rebuild source for v5); listed here only so the size is on record.
- server-1050 `~/Downloads` — 1.9G, contents not inspected; not model-related.

## Phase 4 — server-3090 phase-adapter outputs (Dec 2, 2026, post-report follow-up)

Authorized by Womble's recommendation under the operator's Dec 2 rule (recommendations are pre-approved); the operator asked whether the old phase-adapter outputs are needed — they are not: their merged models were deleted in the Nov 24 purge and the set carries the standing DO-NOT-DEPLOY ruling (web-v1–v13, web-v5-dpo, web-v9-dpo, soup-v1/v2 et al.).

### Inventory — E:\glimmer-mvp (E: free before: 93.61 GB / 475.63 GB)

KEEP (verified before deleting):
- `base` — 56.495 GB (base model tree)
- `output-v2` — 19.828 GB — confirmed the v2 source: contains `adapter/` + `gguf/` subdirs; the LIVE glimmer-ebay-v2's only rebuild insurance. Name matches the expected `output-v2` exactly.
- `venv` — 5.349 GB (out of scope for this task)
- `output` — 0.445 GB — bare name does NOT match the `output-*` pattern (holds adapter/gguf_gguf/trainer + train/merge logs from the first phase); kept under the keep-anything-not-`output-*` rule and flagged in the report.
- Non-adapter dirs kept: `data` (0.017 GB), `diag-pool`, `diag-srcbase`, `downloads`, `fp`, `logs`, `unsloth_compiled_cache`, `__pycache__` (all ~0 GB), plus all loose scripts/logs/Modelfiles in the root.

DELETE list (`output-*` except `output-v2`), sizes GB:
- output-capability-v1 0.445, output-capability-v4 0.445, output-capability-v5 0.445, output-capability-v6 0.445
- output-qwen3-sft 0 (empty MoE output dir)
- output-web-v1 0.445, output-web-v1-dpo 0, output-web-v2 0.445, output-web-v3 0.445, output-web-v4 0.445, output-web-v5 0.445, output-web-v5-dpo 0.863, output-web-v5-dpo-mini 0.863, output-web-v6 0.445, output-web-v7 0.445, output-web-v8 0.445, output-web-v9 0.863, output-web-v9-dpo 1.698, output-web-v9-dpo-long 0, output-web-v9-dpo-mini 1.698, output-web-v9-dpo-p157 1.698, output-web-v9-dpo-p159 1.698, output-web-v10 2.376, output-web-v11 2.376, output-web-v12 2.376, output-web-v13 2.376, output-web-v14 2.376, output-web-v16 0.445, output-web-v17 0.445, output-web-v18 0.445, output-web-v19 0, output-web-v19-dpo 0.863
- No `output-soup-*` dirs exist (already gone). Delete-set total ≈ 28.8 GB across 35 dirs.

`ollama list` before: glimmer-ebay-v2 (live, 20 GB), muse-glimmer:30b-q4_K_M, qwen2.5:32b-instruct-q4_K_M, qwen3:30b-a3b-q4_k_M, qwen3.6:27b — this task touches no Ollama state.

## Phase 5 — server-3090 training venv (Dec 2, 2026, post-report follow-up)

Follow-through on the prune, executed under the operator's Dec 2 rule (recommendations are pre-approved). The venv is recreateable package tooling for the closed training program; the training scripts and data stay as records. Target: ONLY `E:\glimmer-mvp\venv` (~5.35 GB per Phase 4 inventory).

- E: free before: 122.41 GB (Phase 4's deletions already landed; E: was 93.61 GB free at Phase 4 start).
- venv confirmed present before deletion.
- Deleted: `E:\glimmer-mvp\venv` (Remove-Item -Recurse -Force, succeeded).
- E: free after: 127.85 GB → **+5.44 GB reclaimed**.
- Verified after: venv gone; `base` and `output-v2` present; `ollama list` unchanged (glimmer-ebay-v2 live, muse-glimmer base, qwen2.5:32b, qwen3:30b-a3b, qwen3.6:27b). Nothing else touched; server-1050 gateway untouched.

### Phase 4 — Result

- Deleted: all 32 dirs on the delete list (4 capability + output-qwen3-sft + 27 web/dpo), each confirmed DELETED by the removal pass. (The inventory note above said 35 — the actual list count is 32.)
- E: free **93.61 GB → 122.41 GB (+28.80 GB)**, matching the inventoried delete-set size.
- Keep set verified present after: `base`, `output-v2`, `venv`, `output` (kept per rule), `data`, `diag-*`, `downloads`, `fp`, `logs`, `unsloth_compiled_cache`, `__pycache__`. No `output-*` dir remains besides `output-v2`.
- `ollama list` after is byte-identical to before (glimmer-ebay-v2 ad99dce3b5ec + base/personal models) — no Ollama state touched. server-1050 gateway untouched.
