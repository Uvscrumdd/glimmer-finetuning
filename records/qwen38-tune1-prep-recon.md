# QWEN38 TUNE 1 — Prep Recon (2026-12-09)

Local/web investigation only. No server-3090 GPU use, no training, no download started.
Companion records: `qwen38-tune1-run-2026-12-09.md` (run state of record),
`next-window-queue.md` § QWEN38 TUNE 1 (lines ~1010–1022),
`contender-refresh-2026-12-09.md`.

---

## 1. HuggingFace repo for Qwen3.8-27B dense

### Verdict: `Qwen/Qwen3.8-27B` — VERIFIED, not guessed

- URL: https://huggingface.co/Qwen/Qwen3.8-27B
- HF API: `https://huggingface.co/api/models/Qwen/Qwen3.8-27B` returned HTTP 200 on
  2026-12-09 with:
  - `id: Qwen/Qwen3.8-27B`, `author: Qwen`, `private: false`, `gated: false`
  - `sha: 37561816e66b5b9153b1b64c10968c18c1e6f4a0`
  - `lastModified: 2026-11-07T04:42:17Z` (per HF API at recon time)
  - `library_name: transformers`, `pipeline_tag: image-text-to-text`
  - tags include `safetensors`, `qwen3_5`, `license:apache-2.0`
  - `safetensors.parameters.BF16: 27,781,427,952`, `total: 27,781,427,952`
  - `config.architectures: ["Qwen3_5ForConditionalGeneration"]`,
    `config.model_type: "qwen3_5"`, eos `<|im_end|>`, pad `<|endoftext|>`
- Model card (same page, fetched 2026-12-09): "This repository contains model
  weights and configuration files for the post-trained model in the Hugging Face
  Transformers format … compatible with Hugging Face Transformers, vLLM, SGLang,
  TokenSpeed, etc."; 27B params, hidden 5120, 64 layers, context 262,144 native
  (extensible to 1,000,000), Type: Causal Language Model **with Vision Encoder**.
- Independent corroboration (derivative repos all naming the same upstream):
  - `batiai/qwen3.8-27b` on Ollama: "Base model: Qwen/Qwen3.8-27B (Apache 2.0)",
    "All quantized from Qwen's official BF16 weights" —
    https://ollama.com/batiai/qwen3.8-27b
  - `RedHatAI/Qwen3.8-27B-MXFP4`, `FenomAI/Qwen3.8-27B-NVFP4`,
    `unistra/Qwen3.8-27B-NVFP4`, `Jon-Nielsen/Qwen3.8-27B-exl3-6.00bpw` on HF all
    state "quantized version of Qwen/Qwen3.8-27B" / reproduce the official card
    verbatim, with `MODEL_ID = "Qwen/Qwen3.8-27B"` in code.
  - `unsloth/Qwen3.8-27B-GGUF` is the GGUF sibling referenced as the Q8_0
    reference by other cards (GGUF only — NOT the staging target).

### Tie to the Ollama tag `qwen3.8:27b` (digest `aaee06c39dcf`) — VERIFIED

- `GET https://registry.ollama.ai/v2/library/qwen3.8/manifests/27b`
  (Accept: manifest v2) returned HTTP 200 with response header
  **`ollama-content-digest: aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813`**
  — i.e. the given `aaee06c39dcf` is exactly the 12-char prefix of this tag's
  Ollama content digest. The Ollama library page
  https://ollama.com/library/qwen3.8:27b likewise displays
  "aaee06c39dcf · 18GB".
- That manifest (format `gguf`, runner `llamacpp`) layers:
  - model: `sha256:f5f1dd8920d417aac2718b0bda3403da274301efdd6760b4f0f4b864ff2ad57d`,
    16,810,714,464 B, `from: qwen3.8:27b-q4_K_M` → the `:27b` default is **Q4_K_M**
  - projector: `sha256:ac3714bfdddeca31351f2752bf1a63f266f4df87c0b68c895e44945ca704448e`,
    931,146,016 B (vision mmproj, ~0.9 GB)
  - license: `sha256:4c6a8e842ef0…`, 11,345 B; params: 114 B
  - config digest `sha256:492b2922d38e…`, 215 B
- Local records agree: `contender-refresh-2026-12-09.md` line 11 —
  "Ollama tags verified on server-3090 (via server-1050): qwen3.8:27b aaee06c39dcf ✓".
- NOTE: the Ollama tag is a Q4_K_M GGUF (+ projector) derived from the BF16 HF
  weights; it is inference-only, exactly as the spec says. Staging must use the
  HF safetensors repo above, not an Ollama pull / GGUF repo.

### License

**Apache 2.0** — HF API `cardData.license: apache-2.0`, tag `license:apache-2.0`,
a `LICENSE` file (11,544 B) in the repo tree, and the Ollama license layer
(11,345 B). Local spec record agrees: `next-window-queue.md` line 992 and
§ QWEN38 TUNE 1: "qwen3.8:27b (Aug 2026, Apache 2.0, dense 27B)".

### Expected total size and file list (HF tree API, 2026-12-09)

Source: `https://huggingface.co/api/models/Qwen/Qwen3.8-27B/tree/main?recursive=true&expand=true`

- **32 files, total 55,586,107,015 B = 55.59 GB decimal = 51.77 GiB.**
  This matches the spec's "~54 GB BF16 base" planning figure in
  `next-window-queue.md` (within rounding / GB-vs-GiB).
- Safetensors shards alone: 18 shards, sum ≈ 55.56 GB (see table) — the rest is
  tokenizer/merges/vocab/config (~26 MB).

| File | Bytes |
|---|---|
| model-00001-of-00018.safetensors | 3,966,730,552 |
| model-00002-of-00018.safetensors | 3,043,080,328 |
| model-00003-of-00018.safetensors | 2,542,796,952 |
| model-00004-of-00018.safetensors | 3,988,973,152 |
| model-00005-of-00018.safetensors | 2,099,339,864 |
| model-00006-of-00018.safetensors | 3,979,553,696 |
| model-00007-of-00018.safetensors | 2,108,759,344 |
| model-00008-of-00018.safetensors | 3,979,553,696 |
| model-00009-of-00018.safetensors | 2,108,759,344 |
| model-00010-of-00018.safetensors | 3,979,553,696 |
| model-00011-of-00018.safetensors | 2,108,759,344 |
| model-00012-of-00018.safetensors | 3,979,553,696 |
| model-00013-of-00018.safetensors | 2,108,759,344 |
| model-00014-of-00018.safetensors | 3,979,553,696 |
| model-00015-of-00018.safetensors | 2,108,759,344 |
| model-00016-of-00018.safetensors | 3,979,564,040 |
| model-00017-of-00018.safetensors | 2,108,759,344 |
| model-00018-of-00018.safetensors | 3,392,197,344 |
| model.safetensors.index.json | 112,216 |
| config.json | 4,312 |
| generation_config.json | 202 |
| chat_template.jinja | 9,004 |
| tokenizer.json | 12,809,320 |
| tokenizer_config.json | 9,984 |
| vocab.json | 6,722,759 |
| merges.txt | 3,353,259 |
| preprocessor_config.json | 390 |
| video_preprocessor_config.json | 385 |
| README.md | 65,056 |
| LICENSE | 11,544 |
| crc32.txt | 238 |
| .gitattributes | 1,570 |

- Verification handles for staging: repo `sha` above; per-file LFS oids are in
  the tree API response (e.g. shard 1 oid prefix `ba0ce20aae489ad1`, shard 18
  `1d3479509e214946`); `model.safetensors.index.json` for shard inventory;
  `crc32.txt` in-repo lists CRC32s for the small config/tokenizer files only
  (chat_template.jinja `cf59f3ab`, tokenizer.json `6b61f895`, etc. — fetched and
  confirmed 2026-12-09). It does NOT cover the safetensors shards; verify shards
  by size + LFS oid / `snapshot_download` hash checking, as with the prior
  MoE download script pattern (`~/workspace/qwen3-sft/download_qwen3_base.py`,
  which used `snapshot_download(repo_id="Qwen/Qwen3-30B-A3B-Instruct-2507")`
  then printed per-shard sizes, total bytes, and index presence).

### ⚠ Architecture warning — this is NOT the old Qwen3 template/architecture

- HF `config.json`: `architectures: ["Qwen3_5ForConditionalGeneration"]`,
  `model_type: "qwen3_5"`, `language_model_only: false`, text_config hidden
  5120, 64 layers in a repeating pattern (3× linear_attention/Gated DeltaNet →
  1× full_attention, `full_attention_interval: 4`), vocab/token embedding
  248,320, image_token_id 248056. The card calls it a native vision-language
  model built on the Qwen3.5 foundation.
- Consequences for prep (flagged, not resolved here):
  1. The chat template ships as a **separate `chat_template.jinja`** in the HF
     repo (with `enable_thinking` / `preserve_thinking` kwargs per the card),
     not as the Qwen3 Ollama Go template. "Qwen3.8's native chat template" in
     the spec must mean THIS jinja template, loaded from the staged repo.
  2. `render_served.py` (see §3) implements the **Qwen3-30B-A3B MoE Ollama**
     template — do NOT reuse it for Tune 1 rendering.
  3. Whether the dense venv pins recorded for v7 (E:\glimmer-mvp\venv:
     torch 2.11.0+cu128, transformers 5.17.0, peft 0.21.3, trl 1.15.0,
     unsloth 2026.11.6, bitsandbytes 0.50.2, accelerate 1.16.0, datasets 4.8.5 —
     `v7-run-2026-12-02.md` Stage 1) support `Qwen3_5ForConditionalGeneration`
     + Gated DeltaNet in Unsloth `FastModel` is UNVERIFIED. That is exactly
     what spec Phase 1(c) (tokenizer/template verify + smoke-load WITHOUT
     training) must settle before any training launch. Do not assume the
     v7 trainer script clones cleanly.

### Local workspace search — negative results

- No file under `~/workspace` (excluding venv site-packages noise) names an HF
  repo for Qwen3.8, an Ollama manifest, or 3.8 model files. Mentions are only:
  `next-window-queue.md` (§ CONTENDER REFRESH + § QWEN38 TUNE 1),
  `contender-refresh-2026-12-09.md`, `qwen38-tune1-run-2026-12-09.md`, and the
  cron definition under `goals/glimmer-fine-tuning-for-tool-use/crons/`.
  None of them gave an HF repo id — hence the web/HF verification above.
- `~/workspace/training-data/qwen38-tune1-build/` exists but is EMPTY
  (created 2026-12-09 21:23 local) — no prior prep artifacts to reuse.

---

## 2. norm()/FROZEN overlap check — exact method used previously

There are THREE distinct variants in the workspace. Tune 1 must pick the
right one (see the conflict flagged at the end of this section).

### 2a. Current/canonical form — MoE rung 13–17 builders (incl. rung 16)

Files: `~/workspace/training-data/moe-rung16-build/build_rung16.py`
(cloned in rung13/14/15/17 builders; rung16 is the latest complete instance),
registry: `~/workspace/training-data/moe-rung16-build/frozen_prompts.txt`
(19 lines, MD5 `525edafc7fce3b43a72e0e7084699f3b`).

Exact code (build_rung16.py, lines 61–79):

```python
def norm(s):
    return " ".join(s.lower().split())

def user_prompt(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")

frozen = set()
for line in open(os.path.join(HERE, "frozen_prompts.txt")):
    line = line.strip()
    if line:
        frozen.add(norm(line))

base_prompts = set(norm(user_prompt(r)) for r in _base)
```

Validation loop (build_rung16.py, `__main__`): for EVERY row in the final pool,

```python
if norm(user_prompt(row)) in frozen:
    n_frozen += 1
...
check("frozen-prompt overlap rows", n_frozen)   # house assertion; any bad != 0
                                                # appends "ASSERTION FAILED"
                                                # and the script sys.exit(1)s
                                                # WITHOUT writing dataset.jsonl
```

Semantics, precisely:
- Normalization is ONLY lowercasing + whitespace collapsing
  (`" ".join(s.lower().split())`). No punctuation, smart-quote, or dash folding.
- Comparison is **exact set membership** of the normalized FIRST user message
  against the normalized frozen set — not substring matching.
- The frozen set is the 19 verbatim battery/holdout/T7/probe prompts in
  `frozen_prompts.txt` (EB4, TR2, GM2, GM7, DP1, TS1–TS8 shapes, P1–P5 probes,
  incl. both cart phrasings and both garage-speaker phrasings).
- New-slice rows additionally get a prompt-uniqueness check vs the carried base
  and vs each other (`n_new_prompt_clash`, same `norm()`), and a row-hash
  dedupe (`sha256(json.dumps(row, sort_keys=True))`).
- Verified at recon: rung16's own `dataset.jsonl` (400 rows, MD5
  `a0f889c0848ecf3ac645ccb6175fad1c`) scores **0** exact frozen hits under this
  exact code.

Earlier MoE form (rung 6–12, e.g. `moe-rung6-build/build_rung6.py` lines
745–763, `moe-rung9-build/part_validate.py`): same `norm()` idea, but the
frozen set was embedded in the builder and the leak test was applied per-row
with an error string `"{tag}: FROZEN PROMPT LEAK: {u[:60]}"`. Rung 13 moved the
registry out to `frozen_prompts.txt` — use the rung 13–16 file-based form.

### 2b. Dense-line variant — substring FROZEN_USER / FROZEN_EXACT (v8–v20)

Files: e.g. `~/workspace/training-data/v20-mix/build_v20.py` lines 939–1035
(same pattern in build_v8.py … build_v19.py).

- `FROZEN_USER`: a list of KEY SUBSTRINGS (item ids `255690976299`,
  `406527456920`, plus `Bakeware`, `Zillow`, `<surname> Gang`, `SearXNG`,
  `850 EVO`, `GT-BE98`, `GWP-1128`, `6ft HDMI cable`, … and the five probe
  phrasings). A row fails if `any(k in u for k in FROZEN_USER)` for ANY user
  turn `u` — substring, case-sensitive as written, no `norm()`.
- `FROZEN_EXACT` (v20 only): the 19 verbatim frozen prompts (captured from the
  battery TSVs Dec 6, 2026 — same set as rung16's `frozen_prompts.txt`); a
  restored row is screened out if its first user content is in this set
  (exact, un-normalized).
- Dense validation also checks holdout overlap separately, in canonical form:
  `json.dumps(r["messages"][1:], sort_keys=True)` against the same canonical
  form of `v7-mix/holdout.jsonl` rows (messages excluding the system turn).

### 2c. DPO-line variant — punctuation-folding norm() + substring + equivalence rules

Files: `~/workspace/training-data/dpo-build/build_pairs.py` lines 20–58,
`classify.py` lines 5–37, `finalize.py` lines 11–52.

```python
def norm(s):
    s = (s or '').lower().replace('\u2019', "'").replace('\u2014', '-').replace('\u2013', '-')
    return re.sub(r'\s+', ' ', s).strip()
```

- `FROZEN` is a dict keyed by battery id (P1–P6, RP-*, TS1–TS8) of normalized
  prompt fragments; `frozen_hit()` fires on substring either way
  (`v in p or (p in v and len(p) > 25)`) PLUS hand-written task-equivalence
  rules the substring matcher misses (e.g. cheapest+850 evo → TS4-equiv;
  bakeware → RP-GM7-equiv; chang gang → TS8-equiv; either item id →
  TS6/TS7-equiv). `finalize.py` uses a flat list form of the same registry
  with `if fz in ptxt` substring checks.

### ⚠ CONFLICT Tune 1 must resolve before Phase 1(b) can pass as written

Measured at recon with the §2a code, verbatim:

- v7 corpus (`v7-mix/dataset.jsonl`, 50 rows): **27 of 50 rows are EXACT
  frozen-prompt hits** under rung16's `frozen_prompts.txt`
  (rows 0, 1, 2, 7, 9, 10, 17, 18, 19, 20, … — the cart asks, garage-speaker
  asks, Bakeware, GT-BE98 throughput, SearXNG, pre-add cart check, etc.).
  This is by construction: v7's TS67-1 core deliberately rewrote live/battery
  instances with the same asks (see §3), and v7's own validation only required
  **zero holdout overlap** — which does hold: canonical-form
  (`messages[1:]`, sorted-keys JSON) overlap vs `v7-mix/holdout.jsonl` = **0**
  (user-prompt-only overlap vs holdout = 1, for the record).
- Therefore "v7's exact corpus, same rows" (spec) and "norm()/FROZEN overlap
  = 0" (spec, §2a reading) cannot both be true. The run record / spec needs a
  ruling before re-rendering: either (i) the Tune 1 check is the v7-native one
  — canonical holdout overlap = 0 — applied to the re-rendered corpus, or
  (ii) frozen-hit rows are dropped/reworded, which breaks "same rows, only
  base + template change". This recon does not decide it; it flags that a
  literal rung-16 check on the unmodified v7 corpus FAILS 27/50, so a builder
  that asserts 0 and exits (the rung-16 pattern) would produce no dataset.

---

## 3. How prior dense runs rendered the dataset

### 3a. The v7 (dense) pipeline — the one Tune 1 clones

Corpus of record (verified at recon, matches the run record):
- `~/workspace/training-data/v7-mix/dataset.jsonl` — 50 rows,
  MD5 `bbaa0fa186b52cbe9dc720702e5729b4`; format is exactly
  `{"messages": [...]}` per line (OpenAI Messages; NO `tools` field);
  every row carries the canonical 1,109-char system prompt as message 0.
- `~/workspace/training-data/v7-mix/holdout.jsonl` — 5 rows, eval only,
  MD5 `4d2219f582799d2679d0778908d0c4ed`, byte-identical to v6's.
- Build/validation record: `v7-mix/MANIFEST.md` +
  `v7-training-package-2026-12-02.md`; run record: `v7-run-2026-12-02.md`.
  Composition: TS67-1 core 12 + EB4-2 light 3 + 35 lane2 supporting
  trajectories selected by cl100k ≤ 2,040 proxy, clean first reaches, no
  curl/wget, every non-ssh `~/bin/*` reference present in the live server-1050 census.
  Validation: zero `"exec"` tool names (terminal 67 / Composio 25 /
  skill_view 6 calls), zero `--allow-bedroom`, zero holdout overlap
  (canonical form), no duplicate lines.

Filter script — `filter_capability_v7_2040.py` (local clone preserved at
`~/workspace/training-data/v8-mix/server-3090-clone/filter_capability_v7_2040.py`;
ran on server-3090 as `E:\glimmer-mvp\run_filter_capability_v7.bat`):

```python
BASE = r"E:\glimmer-mvp\base"          # <-- tokenizer path: the OLD dense base
SRC  = r"E:\glimmer-mvp\data\glimmer-capability-v7-sft.jsonl"
DST  = r"E:\glimmer-mvp\data\glimmer-capability-v7-sft-2040.jsonl"
CAP  = 2040  # margin under the 2048 trainer max_seq_length
tok = AutoTokenizer.from_pretrained(BASE)
...
text = tok.apply_chat_template(ex["messages"], tokenize=False,
                               add_generation_prompt=False)
n = len(tok(text, add_special_tokens=False)["input_ids"])
if n <= CAP: kept.append(...)
```

Behavior, precisely:
- Tokenizer = `AutoTokenizer.from_pretrained(BASE)` where BASE was the old
  dense base tree `E:\glimmer-mvp\base` — i.e. Meta Muse Glimmer 30B,
  `meta-models/Muse-Glimmer-30B` bf16 (56.49 GB), per
  `capability-run-plan-2026-11-28.md` line 16. (Training itself loaded the
  sharded copy `D:\glimmer-mvp\base-sharded`; the FILTER's tokenizer path was
  the E: tree — `v7-training-package-2026-12-02.md` Phase 3.)
- Rendering = the **base tokenizer's own `apply_chat_template`**, with no
  `tools=` argument (the v7 rows carry no tool definitions; tool calls are
  inside the messages), `tokenize=False`, `add_generation_prompt=False`;
  length = token count of that rendered text with `add_special_tokens=False`.
- Side effect: `normalize_args()` first parses any string-form tool-call
  `arguments` back to dicts (the four folded candidates on lines 15–18),
  printing each normalization.
- Result at v7 staging and re-verified identically at launch: **total=50,
  kept=48, dropped=2** — ex17 (lane2 browsing row 21, 2,099 tok) and ex46
  (lane2 music row 97, 2,160 tok). All 15 targeted rows survived. The trainer
  consumed only the filtered 48-line file. NOTE for Tune 1: re-rendering in
  the Qwen3.8 template will change every row's token count, so the 48/50
  split does NOT carry over — the filter must be re-run with the 3.8
  tokenizer and its dropped set re-recorded.

Trainer rendering — `train_capability_v7_r16s2048.py` (same local clone dir):
- `FastModel.from_pretrained(model_name=r"D:\glimmer-mvp\base-sharded",
  max_seq_length=2048, load_in_4bit=True)` (Unsloth), QLoRA r16/α32,
  dropout 0, target modules q/k/v/o/gate/up/down, gradient checkpointing
  "unsloth", seed 3407.
- Each row re-rendered identically:
  `text = tokenizer.apply_chat_template(ex["messages"], tokenize=False,
  add_generation_prompt=False)` where `tokenizer` is the one returned with
  the base model; rows become `{"text": text}` for TRL `SFTTrainer`
  (`dataset_text_field="text"`).
- SFTConfig: batch 1, grad accum 8, 3 epochs, LR 1e-4 (the docstring's
  "LR 2e-4" is stale header text; the config and the run record both say
  1e-4), max_grad_norm 1.0, `paged_adamw_8bit`, bf16, save_strategy "no",
  plus the ProbeTrainer NaN-guard. Run result: 18/18 steps
  (48 ex × 3 ep), mean loss 1.327, peak VRAM 21.28 GiB (`v7-run-2026-12-02.md`).

So for Tune 1 the "re-render" is a tokenizer/template swap at exactly two
places — the filter's `AutoTokenizer.from_pretrained(BASE)` and the trainer's
`tokenizer.apply_chat_template(...)` — with BASE pointing at the staged
Qwen3.8 tree. There is no separate dense-side renderer file to edit.

### 3b. The MoE pipeline's renderer — for contrast, do NOT use for Tune 1

`~/workspace/training-data/moe-rung16-build/render_served.py` (7,488 B):
a hand-written Python re-implementation of the Ollama stock **Qwen3** chat
template, "extracted verbatim from /api/show for qwen3:30b-a3b-q4_k_M"
(its docstring), under the hermes serving config IsThinkSet=True,
Think=False (empty-`<think>` priming + ` /no_think` suffix on the last user
turn). Key semantics: system+tools in one `<|im_start|>system` block, tools
as Go-marshaled `{"type":"function","function":{…}}` with the parameters'
`"required"` key stripped (empirical parity finding), assistant content XOR
tool calls (content wins, calls dropped), calls as one `<tool_call>` block of
compact sorted JSON lines, tool results as `<tool_response>` user turns,
final assistant turn unterminated in `render()`; `render_training()` appends
the terminating `<|im_end|>`. MoE rows carry `{"messages": [...],
"tools": [names…]}` and builders resolve names via `tool_defs.json` in the
same directory; builders assert rendered length ≤ 8,618 **characters**
(rung16 max was under that ceiling) — a character ceiling, unlike the dense
filter's 2,040-**token** cap. None of this applies to the dense Tune 1
re-render except as a warning: it encodes a different model's template.

---

## Summary for the prep phase

1. Stage `Qwen/Qwen3.8-27B` (HF, Apache 2.0, sha
   `37561816e66b5b9153b1b64c10968c18c1e6f4a0`), 32 files / 55,586,107,015 B,
   18 safetensors shards, on server-3090 D:. Ollama `qwen3.8:27b`
   (`aaee06c39dcf2437…`, Q4_K_M GGUF + 0.93 GB projector, 18 GB total) is
   verified to be the same model's inference build.
2. Overlap check: canonical current code is rung16's `norm()` + exact-set
   membership vs `moe-rung16-build/frozen_prompts.txt` (§2a) — but it scores
   27/50 on the v7 corpus by construction. A spec ruling (holdout-canonical
   check vs frozen check) is required before Phase 1(b) can be signed off.
3. Dense rendering was never a custom renderer: filter + trainer both call
   the base tokenizer's `apply_chat_template(messages,
   add_generation_prompt=False)`; the filter's tokenizer path was the old
   base at `E:\glimmer-mvp\base`, cap 2,040 tokens, 50 → 48. For Tune 1,
   point both at the staged Qwen3.8 tree (whose template is the repo's
   `chat_template.jinja`, architecture `Qwen3_5ForConditionalGeneration`)
   and re-run the filter — counts and drops will change, and venv/Unsloth
   support for the qwen3_5 architecture is still to be smoke-proven.
