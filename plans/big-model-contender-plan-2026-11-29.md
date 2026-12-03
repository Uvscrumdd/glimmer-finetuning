# Big-model contender — research + swap-in plan (2026-11-29)

**Question (the operator, Nov 29):** while the glimmer-ebay-v3 eval runs, find the best "big model"
contender to replace the Glimmer 30B base for the 3090 bot, and devise the plan to swap it
in and bring it up to where we are today.

**Status: RESEARCH + PLAN ONLY.** Written during the v3 run's server-3090 window — no server-3090
contact, no downloads, no GPU use. Execution needs a later window the operator grants, and starts
only after the v3 run's cleared verification.

**Use case every candidate is judged against:** hermes-agent v0.22.7 driving a Discord bot
that does dozens of sequential tool calls per task (terminal, browser driver, Composio),
strict tool-schema fidelity, page-state tracking, recovery after failures, zero fabrication
tolerance. Served by Ollama on ONE RTX 3090 24GB (server-3090). Working context today: **ctx
65536** (sessions compact at ~200K chars of tool output ≈ 50–60K tokens, so 64K is the
bot's real working memory, not a spec-sheet number). Current incumbent: glimmer-ebay-v2,
QLoRA SFT of Meta Muse Glimmer 30B, q4_K_M, custom Modelfile (RENDERER/PARSER glimmer).
Measured v2 weaknesses to beat: invented tool names, wrong schema keys, bound-page state
loss, poor failure recovery, search-coverage judgment. Multi-call tasks take 1–3 min on v2.

---

## 0. The headline finding: dense 32B does not fit this job on this card

The earlier framing ("a top-tier ~32B at Q5/Q6 beats Glimmer 30B at Q4") does **not**
survive the KV-cache math at the bot's working context:

- Qwen3-32B / Qwen2.5-32B (dense): 64 layers × 8 KV heads × 128 head-dim → **262,144
  bytes/token of KV in bf16** (llmhardware.io's worked math from the config.json, read
  2026-11-29). At 64K context that is **16 GiB of KV cache alone** (8 GiB at q8_0,
  ~4.3 GiB at q4_0).
- Weights: Q4_K_M 19.8–20.2 GB, Q5_K_M 23.2 GB, Q6_K 26.9 GB (Ollama library tags +
  Qwen/Qwen3-32B-GGUF file listing, read 2026-11-29).
- Totals on 24 GB: Q4 + 64K q8_0 KV ≈ 28.4 GB ✗ · Q4 + 64K q4_0 KV ≈ 24.5 GB ✗ (zero
  margin, before runtime overhead) · Q5 at any 64K KV ✗✗. The only dense-32B
  configuration that fits at all is **Q4_K_M + 32K context + q4_0 KV ≈ 23.2 GB** — i.e.
  half the working context with a doubly-quantized cache. Ollama's own qwen3:32b library
  build is listed at a 40K context window for the same reason.
- What 32K costs this bot: compaction fires roughly twice as often, mid-task state
  (which page is bound, what the last three tool results said) is exactly what gets
  summarized away — state loss is already one of v2's measured weaknesses. Halving the
  context to buy a denser model trades away the resource the weakness lives in.

**So the honest "big model" class on 24 GB at 64K context is the ~30B-total / ~3B-active
MoE class** (plus GLM's compressed-KV Flash design). That is where the real contenders
are. The 70B class is evaluated in §1.6 and rejected on throughput arithmetic.

A second honesty note: **no public benchmark proves any candidate beats Glimmer on
the operator's tasks.** Glimmer is a custom model with no public BFCL number; the candidates'
BFCL/tau² scores are full-precision, vendor- or leaderboard-run, on generic function
calling — suggestive, not decisive. The only common yardstick is the operator's own batteries.
That is why Phase 0 (stock head-to-head, §4) exists and why "stop and report" is a real,
pre-committed outcome of it.

---

## 1. Candidate survey

### 1.1 Qwen3-30B-A3B-Instruct-2507 — MoE, non-thinking ★ PRIMARY (see §3)

- **Shape:** 30.5B total / 3.3B active, 48 layers, 4 KV heads × 128 head-dim, 128 experts
  (8 routed). Native context 256K. Apache 2.0. The July-2025 "2507" refresh of the A3B
  line, split into dedicated Instruct (non-thinking) and Thinking variants — this is the
  non-thinking one.
- **Sizes (Ollama library, read 2026-11-29):** `qwen3:30b-a3b-instruct-2507-q4_K_M` =
  **19 GB**. Community GGUFs: Q4_K_M 18.56 GB, Q5_K_M ~22 GB (everylocalai quant table).
- **Tool calling:** BFCL v3 **65.1** (lab-reported, via Respan's BFCL-v3 table, read
  2026-11-29). For calibration on the same table: Qwen3-30B-A3B-Thinking-2507 72.4,
  Qwen3-Coder-30B-A3B 62.2. (BFCL's own current overall leaderboard, Nov 2026, scores
  differently — it folds in cost/multi-turn weightings; cross-source BFCL numbers are
  NOT interchangeable, and this plan never mixes them in one comparison.)
- **Throughput on a 3090, measured:** **207.6 ±0.8 tok/s decode, single-stream**, Q4_K_M,
  llama.cpp, fully GPU-resident, peak VRAM 17.9 GB at 4K context; prefill 4,324 tok/s;
  decode at 16K-deep cache 146 tok/s (fitmyllm RTX 3090 report, measured 2026-07-31,
  read 2026-11-29). Independent estimates bracket it lower (~103–141 tok/s,
  freellmarena / canrunllm) — plan on **100–200 tok/s class**, still 3–6× the dense-30B
  class. Caveat: a documented Ollama Qwen3 performance regression (0.15.5→0.15.6 era;
  users reported 35→12 tok/s on 3090s) means Phase 0 must measure speed on the actual
  server-3090 Ollama build, not trust llama.cpp numbers.
- **Why it fits the use case:** non-thinking = no reasoning-token latency tax and no
  think-tag leakage risk in a 30-call loop; qwen3moe is the most battle-tested MoE arch
  in Ollama and in Unsloth (the Phase 23 recipe transfers almost mechanically, §5);
  official Ollama library tag with native tools support.

### 1.2 Qwen3.6-35B-A3B — MoE, hybrid-attention, thinking ★ RUNNER-UP (see §3)

- **Shape:** 35.5B total / ~3B active, released 2026-04-15/16 as Qwen3.5-35B-A3B's
  successor. Hybrid architecture: 40 layers in 10 blocks of 3× Gated DeltaNet (linear
  attention, no KV) + 1× Gated Attention — so only 10 layers carry a KV cache. Native
  context 262K. Apache 2.0. Vision encoder built in (mmproj available; the bot doesn't
  need it). Thinking ON by default, switchable off.
- **Sizes:** official Ollama `qwen3.6:35b` Q4_K_M **20.2 GiB** (studiotvai, read
  2026-11-29); Unsloth UD-Q4_K_XL ~21 GB, Q5_K_M 24.1 GB (bartowski listing).
- **KV math (the structural win):** 32K of context adds only **0.63 GiB** of BF16 KV
  (studiotvai VRAM table) → 64K ≈ 1.3 GiB, 128K ≈ 2.5 GiB. Total at 64K ≈ 20.2 + 1.3 +
  ~1 overhead ≈ **22.5 GB — fits at full f16 KV with margin**, the only candidate that
  holds 64K without touching KV quantization.
- **Agentic numbers (vendor, via a 2026-08-03 agent-model survey):** SWE-bench Verified
  73.4 (vs Qwen3-Coder-30B's 51.6), MCPMark 37.0, Tool Decathlon 26.9; its predecessor
  Qwen3.5-35B-A3B posts BFCL v4 67.3 and tau²-bench 81.2 (vendor). No neutral-party row
  measures it against §1.1 on the same benchmark — the ceiling claim is real but
  vendor-sourced.
- **Risks (why it's not the primary):** (a) thinking-by-default — every tool call pays
  reasoning tokens unless `think: false` is passed and honored end-to-end (community
  GGUF cards explicitly warn about this); (b) newest arch (`qwen35moe`) = newest
  llama.cpp/Ollama code path — community GGUFs needed hand-written ChatML Modelfiles to
  make Ollama report tools correctly, and MLX-side reports describe Qwen3.5/3.6
  non-Coder models failing to emit tool_calls under parser auto-detection (different
  backend than ours, same failure family); (c) SFT: Unsloth QLoRA over hybrid
  DeltaNet layers is the least-proven step in this whole plan (module names/targets
  differ from standard attention); (d) a reported CUDA 13.2 low-bit GGUF gibberish bug
  (driver-level, all providers) — server-3090's driver stack must pass a coherence smoke at the
  serving quant before any eval token is spent.

### 1.3 Qwen3-Coder-30B-A3B-Instruct — same-arch alternate

- Same qwen3moe envelope as §1.1 (Ollama `qwen3-coder:30b-a3b-q4_K_M` = **19 GB**, 256K
  context, Apache 2.0), non-thinking by design, purpose-built for agentic tool loops
  (terminal + browser use are its home turf; it's an Ollama-recommended agent model).
- BFCL v3 (vendor numbers via the Cerebras REAP model card, read 2026-11-29): Non-Live
  83.9, Live 76.2, **Multi-Turn only 29.6**, Overall **63.2**; tau² Retail 62.6. The
  multi-turn subscore is the weakest published number in this survey — and multi-turn
  statefulness is precisely this bot's job. Coding-tuned distribution is also a worse
  match for shopping/browsing conversation than the general instruct line.
- **Role in the plan:** drop-in alternate if §1.1's Phase 0 shows tool-format problems —
  identical fit/speed/serving math, zero replanning. Not the primary: 2507-Instruct's
  overall BFCL is higher and its tuning is general-purpose.

### 1.4 GLM-4.7-Flash — MoE, compressed KV, thinking — third

- **Shape:** 30B total / ~3B active, Zhipu, released ~2026-01-20, **MIT license**.
  Context 131K on the card (secondary write-ups say ~198–200K — unsettled in sources).
- **Sizes/speed:** Ollama `glm-4.7-flash` Q4_K_M ≈ **19 GB**; fitmyllm measured the
  weights at 17.1 GB, peak 17.5 GB, and **149.3 tok/s decode on a 3090** — second-fastest
  measured in this survey. KV is small (fitmyllm's theory column: ~0.8 GB at 16K →
  ~3.3 GB at 64K), so 64K fits comfortably (~21 GB total).
- **Tool calling:** BFCL v3 **74.6** on a third-party leaderboard (April 2026, via
  pricepertoken data) — the highest BFCL v3 number in this survey; tau²-bench **79.5**
  (vendor). Cross-source caution applies with force: no single neutral benchmark row
  contains GLM-4.7-Flash and the Qwen candidates together.
- **Why only third:** (a) it is a thinking model with documented monologue latency
  (community Ollama builds exist specifically to route its thinking out of the content
  channel); (b) fitmyllm's post-quantization probes on the actual 3090 bench flagged it
  **"Works 56% ⚠" with looping = yes** — a 15-probe smoke test, not a quality verdict,
  but looping is the one failure class this bot cannot tolerate, and the same probes
  scored §1.1 at 88% with no looping; (c) thinnest hermes/Ollama track record of the
  three. It stays on the list: if both Qwen options fail Phase 0, GLM is next, with the
  looping question as its first Phase 0 probe.

### 1.5 Qwen3-32B / Qwen2.5-32B-Instruct (dense) — surveyed, rejected on fit

- Qwen3-32B's tool calling is genuinely strong — BFCL v3 **70.3 thinking / 63.0
  non-thinking** (Qwen3 Technical Report) — and Qwen2.5-32B-Instruct is a proven
  tool-caller a generation older. Both are rejected by §0's math, not by quality: on
  this card they are 32K-context models, and this bot's working context is 64K. If
  the operator ever moves the bot to a 48GB card, Qwen3-32B at Q6_K + 64K becomes the first
  name on the list.

### 1.6 70B class at Q4 with partial CPU offload — rejected on throughput arithmetic

- Llama-3.3-70B-Instruct Q4_K_M = **42.5 GB** file; ~55% of weights must live in system
  RAM on a 24 GB card. Measured/estimated single-3090 decode, from four independent
  sources read 2026-11-29: **0.8–1.3 tok/s** (bandwidth calculator), **~1.8 tok/s**
  (llamabuilds), **4.2 tok/s** (craftrigs, with hand-tuned layer split), **~5–6 tok/s**
  (craftrigs community reports, 24/80 layers on GPU). Take the most generous: 6 tok/s.
- The bot's arithmetic: a typical tool turn generates ~300–800 tokens. At 6 tok/s that
  is **1–2 minutes per call**; tasks run 15–85 calls → **half an hour to three hours per
  task**, vs 1–3 minutes total today. At the more typical 2 tok/s, triple that. A 70B
  would need to be not somewhat better but *categorically* better to justify a 10–50×
  slowdown, and nothing in its benchmark profile claims that. **Verdict: no.** (Qwen2.5-72B
  is the same shape and gets the same answer.)

### 1.7 Also surveyed, not carried forward

gpt-oss-20b (fastest measured single-stream on the 3090 bench, 227 tok/s — but a 20B
reasoning model whose post-quant probes scored 44% with channel-format leakage; smaller
than the incumbent class, wrong direction), Nemotron 3 Nano 30B-A3B (weakest agent
numbers of the MoE shortlist: BFCL v4 53.8 vendor / 41.6 BFCL v3 third-party),
Mistral Small 3.2 24B and Gemma 3 27B (dense; measured 54.0 / 42.6 tok/s on the 3090
bench; no tool-calling evidence that beats the Qwen MoEs, and Gemma's Ollama template
history is poor), Qwen3-30B-A3B-Thinking-2507 (BFCL 72.4 but thinking-token latency in
every tool turn — the Instruct sibling exists precisely to avoid that tax).

---

## 2. Fit math on 24 GB (the bot's configuration: ctx 65536, single stream)

KV/token (bf16) = layers-with-KV × KV-heads × head-dim × 2 (K+V) × 2 bytes.

| Candidate | Weights (serving quant) | KV/token | KV @64K | Total @64K | Verdict |
|---|---|---|---|---|---|
| **Qwen3-30B-A3B-Instruct-2507** Q4_K_M | 18.6–19 GB | 96 KiB (48L × 4KV × 128) | 6.3 GB f16 / **3.2 GB q8_0** / 1.6 GB q4_0 | **22.9 GB with q8_0 KV** (canrunllm's worked table) | ✅ FITS — requires `OLLAMA_KV_CACHE_TYPE=q8_0` (see risk R1) |
| Qwen3-Coder-30B-A3B Q4_K_M | 19 GB | 96 KiB (same arch) | same as above | ~22.9 GB with q8_0 KV | ✅ FITS (same condition) |
| **Qwen3.6-35B-A3B** Q4_K_M | 20.2 GB | ~20 KiB effective (10 KV layers) | ~1.3 GB f16 | **~22.5 GB, f16 KV** | ✅ FITS with margin; 128K also fits (~23.8 GB) |
| GLM-4.7-Flash Q4_K_M | 17.1–19 GB | ~50 KiB effective | ~3.3 GB | ~20.5–21 GB | ✅ FITS |
| Qwen3-32B Q4_K_M | 19.8–20.2 GB | 256 KiB | 16 GB f16 / 8 GB q8_0 | 28.4 GB (q8_0) | ✗ NO FIT at 64K; 32K-only (§0) |
| Qwen2.5-32B Q4_K_M | 19.9 GB | 256 KiB | same | same | ✗ NO FIT at 64K |
| Llama-3.3-70B Q4_K_M | 42.5 GB | — | — | offload | ✗ (§1.6) |
| Incumbent glimmer-ebay-v2 Q4_K_M | ~20 GB (incl. mmproj) | Glimmer arch | — | runs today at 65536 | — (baseline) |

Runtime overhead allowance used above: ~0.5–1 GB (llama.cpp buffers + Ollama), consistent
with fitmyllm's measured peak-vs-weights deltas (e.g. 2507: 17.3 GB weights → 17.9 GB peak
at 4K context). Desktop processes on server-3090 already coexist with v2's ~20 GB today.

**What if a candidate only fit at 32K?** None of the three carried candidates needs that
compromise. It is recorded here because it was the dense models' only path: the cost
would be compaction at half the current token budget — judged a regression, not a
trade (§0).

---

## 3. The pick

**PRIMARY: Qwen3-30B-A3B-Instruct-2507** (`qwen3:30b-a3b-instruct-2507-q4_K_M`, 19 GB)
- Deciding numbers: **207.6 tok/s measured decode on a real RTX 3090** (3–6× the
  incumbent's dense class) with prefill 4,324 tok/s — task wall-clock is the bot's
  scarcest resource after correctness; **BFCL v3 65.1** lab-reported with a
  general-instruct (not code-only) distribution; **non-thinking** — zero reasoning-token
  tax across dozens of sequential calls; **fits 64K** (with the q8_0 KV setting, R1);
  qwen3moe is the lowest-risk arch for both Ollama serving and the Phase 23 Unsloth
  recipe transfer.

**RUNNER-UP: Qwen3.6-35B-A3B** (`qwen3.6:35b`, Q4_K_M, 20.2 GiB)
- Deciding numbers: highest agentic ceiling in the field (vendor SWE-bench Verified
  73.4; predecessor BFCL v4 67.3 / tau² 81.2) and the **best fit math of any candidate**
  (64K at f16 KV, ~22.5 GB total; even 128K fits). Held back only by maturity:
  thinking-by-default, newest serving/template code path, unproven QLoRA target-module
  story on hybrid DeltaNet layers. If the operator prefers ceiling over certainty, swap the
  order — the phases below are written so either model can be "the candidate" with only
  the named deltas changing.

**Alternate (no replan needed):** Qwen3-Coder-30B-A3B if the primary's Phase 0 shows
tool-format trouble. **Third:** GLM-4.7-Flash, gated on a looping probe.

---

## 4. Hermes / Ollama compatibility — what changes vs the glimmer setup

- **Renderer/parser:** v2's Modelfile hand-declares `RENDERER/PARSER glimmer` with
  `TEMPLATE {{ .Prompt }}` because Glimmer is a custom arch. All carried candidates are
  first-class Ollama library models: the stock tag carries its own native renderer/
  parser and embedded chat template (ChatML-family for the Qwens). The swap replaces
  the hand-rolled Modelfile with **the stock tag's own Modelfile as the base** — for the
  SFT build, `ollama show <stock tag> --modelfile` is copied and only the FROM line and
  the bot's parameters (num_ctx 65536, sampling) are changed. Sampling note: v2 runs
  temp 1 / top_k 64 / top_p 0.95 (Glimmer's card values); Qwen3-family recommended
  non-thinking sampling is temp 0.7 / top_p 0.8 / top_k 20 — Phase 0 runs the vendor
  values, and any change from them is an eval-visible decision, not a silent default.
- **The channel that matters:** hermes talks to Ollama's OpenAI-compatible `/v1`
  endpoint with `tool_choice=auto`, and the evidence is blunt about the failure mode —
  in a published six-task agent comparison (usepolyglot.dev, updated 2026-10-01),
  models that emit tool calls as *text* instead of on the native channel scored **0%
  with zero tool calls through Hermes**, however good the prose looked. Hermes' text
  parsers do not rescue a model that won't use the channel. **Phase 0 therefore tests
  the native channel explicitly, with the real hermes system prompt + full tool
  payload** (a second published failure — hermes-agent issue #152731 — shows small
  models dropping tool calls under the full ~12K-char hermes prompt while passing toy
  prompts; at 30B this is unlikely, but the smoke uses the real prompt shape so the
  question is answered, not assumed).
- **Known pitfalls, by candidate:** Qwen3 family — think-tag leakage is a non-issue for
  the non-thinking primary; for the runner-up, `think: false` must be verified as
  honored through hermes' request path, or every call pays reasoning tokens. Imported
  community GGUFs without a native renderer are documented to hit chat-template bugs
  under tool calls → **official library tags only** for stock eval; our own SFT GGUF
  gets its Modelfile cloned from the stock tag (§5). Ollama version sensitivity is
  real (the Qwen3 speed regression; an Aug-2026 `/v1` hang on a newer Qwen tag that
  took until Oct-2026 to resolve) → Phase 0 records server-3090's Ollama version and
  smoke-tests chat + tools + speed on that exact build before any battery runs.
- **Eval pointing:** identical to the v3 eval pattern — the candidate is served by name
  in Ollama; eval sessions run from a scratch hermes home whose config `default:` names
  the candidate tag. The live gateway and the 3090 bot's config are untouched until
  Phase 3.

---

## 5. The phased plan (execution in a later the operator-granted window)

Sequencing rule inherited from the v3 run: training and serving never share the GPU;
every stage names its process/PID in a RUN-STATE file; no detached stages; "cleared"
means ≥60 s sustained verification. Phase 0 is serving-only (no training), so the bot
stays live on v2/v3 except for the eval sessions themselves, which run one at a time.

### Phase 0 — STOCK head-to-head (the decision gate)

1. **Pre-pull (can be done outside the window — no GPU involved):** `ollama pull
   qwen3:30b-a3b-instruct-2507-q4_K_M` — 19 GB to the Ollama store on C: (146.7 GiB
   free ✓). Needs the operator's OK only as a machine/bandwidth action (Q3, §6).
2. **Serving config:** set `OLLAMA_KV_CACHE_TYPE=q8_0` (+ flash attention) on the server-3090
   Ollama service and restart it — required for the primary's 64K fit (§2). Record the
   prior setting; this is reversible and is itself part of what's being evaluated (R1).
   Verify v2 still loads and answers at 65536 under the new setting before proceeding.
3. **Smoke (all must pass before any battery):** Ollama version recorded; coherence
   probe at the serving quant (gibberish check, R5); native-channel tool-call test with
   the real hermes prompt + tool payload (structured `tool_calls` returned, terminal
   selected, no text-channel calls); think-tag absence check; measured decode tok/s on
   this build (accept if ≥60 tok/s — half the lowest published estimate; investigate
   before proceeding if below).
4. **Batteries (scratch hermes home pointed at the stock tag; GT re-verified on the
   day, per suite rule):** T7 full set (TS1–TS8) · browsing task B2 · gauntlet T1 + T3
   spots. Score against v2's recorded lines (T7 attempt 2: first-choice 7/8 · hops 5 ·
   completed 5/8 · 1 flag) and v3's recorded lines from the current run.
5. **DECISION RULE (stated in advance):** proceed to Phase 1 only if stock candidate
   ≥ v2 on **first-choice tool selection** AND **ACT fluency** (B2: correctly-formed
   `--actions` payloads, href-bound click, click→read as one motion) **with zero
   fabrication**. Anything less → stop, restore the KV setting if desired, report; the
   incumbent stays and this plan's remaining phases are moot. A tie on quality with the
   measured speed advantage (≥2×) also proceeds — wall-clock is a scored axis in this
   program.
   *Cost: ~19 GB disk (kept), ~2.5–4 h of window (pull if not pre-pulled ~20–45 min,
   smoke ~30 min, batteries ~1.5–2.5 h).*

### Phase 1 — SFT bring-up (only on a Phase 0 pass)

1. **Arch-support spike first (30 min, kills the runner-up's biggest unknown early if
   the candidate were 3.6; near-formality for the primary):** load the candidate base in
   the server-3090 venv's Unsloth, enumerate module names, confirm the LoRA target list
   resolves, run a 1-step smoke train on one example. No spike pass → no run.
2. **Base weights:** HF safetensors for `Qwen/Qwen3-30B-A3B-Instruct-2507` (~61 GB bf16)
   → stage on E: (95.4 GiB free ✓). Unsloth consumes them in 4-bit directly; no sharded
   copy needed.
3. **Re-render the dataset:** `~/workspace/training-data/v3-mix/dataset.jsonl` (39
   examples; the text is base-agnostic hermes message JSON) rendered through the
   candidate's own chat template + tokenizer: assistant tool calls in the candidate's
   native tool-call syntax, tool results in its native tool-response role — the same
   transformation the Glimmer render performs, with the template swapped. **Re-run the
   ≤2,040-token real-tokenizer filter and record kept/dropped** (the v3 run's render
   dropped 1 of 39 at 2,193 Glimmer tokens; the Qwen tokenizer will recount every row —
   expect 38–39 kept; any drop is the recipe working, and is recorded, not patched).
   The 5-example holdout stays held out, untouched.
4. **Recipe (Phase 23, adapted):** QLoRA r16/a32, seq 2048 (never 2304), LR 1e-4, clip
   1.0, 3 epochs, batch 1×8, paged_adamw_8bit, bf16, **gradient NaN-guard verbatim**
   (it lives in the trainer wrapper, arch-independent). What changes vs the Glimmer
   run: chat template + special tokens (`<|im_start|>`/`<|im_end|>` family); target
   modules — attention q/k/v/o keep their names, MLP targets resolve to the MoE expert
   linears (gate/up/down per expert) + shared expert, as enumerated in the spike;
   scripts cloned from the capability-v3 set with path-only diffs, path-verified
   before launch (Phase 22 lesson). What must be re-validated: adapter finiteness scan,
   and a post-merge spot check that the merged model still emits the native tool-call
   format (merge/convert is where format regressions would enter).
5. **Merge + convert:** merged bf16 ~61 GB → D: (160.3 GiB free ✓); convert to GGUF,
   `ollama create glimmer-ebay-v4-candidate` (working name; final tag is the operator's call,
   Q6) at **Q4_K_M** so the §2 serving math is unchanged. No mmproj (text-only model —
   v2's 3.85 GB projector simply doesn't exist here).
   *Disk budget, peak transient: base 61 (E:) + merged 61 (D:) + GGUF 19 (D:) + adapter
   ~0.5 (E:) ≈ 142 GB across two drives — fits today's free space with margin on each
   drive. Time: spike+render ~1 h, train ~15–35 min (39-example class; Phase 25
   analogue: 52 rows in 12.5 min), merge ~6 min, convert ~17 min (recorded bands).*

### Phase 2 — Eval gate (identical to the v3 gate)

- Holdout 5/5 (the same five, run fresh against the candidate) · T7 bar **twice
  consecutively** (first-choice ≥7/8, unjustified hops 0, completed 8/8, flags 0) ·
  eBay gate (fresh cheap LIVE item, human route, any Error Page/403 = fail) · zero
  fabrication anywhere (§3.4 clause). GT re-verified on the day; TS6 stays re-based
  (406527456920 permanently dead).
- **Plus the head-to-head table:** v2 recorded · v3 recorded · candidate stock (Phase 0)
  · candidate SFT — same batteries, same stack, one table in the run audit. The SFT
  model must beat its own stock line on the trained behaviors (phantom reaches, coverage,
  ACT fluency) without regressing the stock model's wins; an SFT that only matches
  stock argues for serving stock, and the audit must say so if so.

### Phase 3 — Swap (only on a full Phase 2 pass; deployment remains the operator's call)

The Nov 17 pattern, verbatim: backup `~/.hermes-3090/config.yaml` →
`config.yaml.bak-pre-bigmodel-<date>`; edit `default:` → the candidate tag (the only
string changed); leases = 0 twice; SIGTERM the exact gateway PID; relaunch identically
(`HERMES_HOME=/home/the operator/.hermes-3090 setsid nohup hermes gateway run`); verify
Discord connected + verifier plugin registered; live probe through the Discord
self-test route (one cart question, grounded, 0 flags). **Rollback** is the same
procedure in reverse against the backup. Tags retained throughout: glimmer-ebay-v2,
glimmer-ebay-v3, the stock candidate tag — nothing is deleted by a swap. Cleared
verification (≥60 s sustained: GPU state, serving probe, leases, final disk figures)
closes the window.

---

## 6. Risks + open questions for the operator (each with a recommended default)

- **R1 — KV cache quantization (primary only).** The primary fits 64K only with
  `OLLAMA_KV_CACHE_TYPE=q8_0`, a service-level Ollama setting that applies to every
  model the server-3090 Ollama serves (including v2, during the same window). q8_0 KV is
  widely used and near-lossless, but it is a real change to the incumbent's serving
  config. *Default: accept it for the eval window; Phase 0 step 2 verifies v2 under it
  before any candidate battery, and the setting is restored on a Phase 0 fail if the operator
  prefers.* (The runner-up needs no such change.)
- **R2 — Ollama version on server-3090.** Unknown from this side; two 2026 incidents (Qwen3
  speed regression; a Qwen-tag `/v1` hang) were version-specific. *Default: record and
  smoke-test the installed build in Phase 0; upgrade only if the smoke fails, and only
  with the operator's OK (it restarts his serving).*
- **R3 — Download time.** Stock pull 19 GB now; the ~61 GB HF base only if Phase 0
  passes. *Default: pre-pull the stock tag outside the window (no GPU, pure
  disk/bandwidth); pull the base inside the Phase 1 window.*
- **R4 — Thinking models.** Only the runner-up and GLM carry this risk. *Default: the
  non-thinking primary makes it moot; if the runner-up is ever promoted, `think: false`
  honoring through hermes is a Phase 0 smoke item, not an assumption.*
- **R5 — Low-bit GGUF gibberish bug (CUDA 13.2, driver-level, reported across
  providers).** *Default: Phase 0's coherence probe runs before any battery; on failure,
  cross-check the same GGUF under llama.cpp before blaming the model, and report.*
- **R6 — Benchmark evidence is thinner than it looks.** BFCL numbers here come from
  three different scorings (technical report, lab-reported table, current overall
  leaderboard) and vendor agentic numbers have no neutral cross-check; GLM's headline
  74.6 and its 56%/looping bench probes genuinely conflict. *Default: treat all of it
  as a prior, not a verdict — Phase 0's decision rule is the verdict.*
- **Q1 — Tag name for the SFT build** (working name `glimmer-ebay-v4-candidate`).
  *Default: keep the working name through eval; name the deployed tag at swap time.*
- **Q2 — Sampling parameters.** Vendor non-thinking values (0.7/0.8/20) vs v2's current
  (1.0/0.95/64). *Default: vendor values for all candidate eval; revisit only on
  evidence.*
- **Q3 — Pre-pull authorization** for the 19 GB stock tag (R3). *Default: yes, once
  the operator approves this plan.*

---

## Sources (all read 2026-11-29)

- Ollama library tags pages (qwen3, qwen3-coder) — tag sizes, context windows, tools
  capability. ollama.com/library/qwen3/tags; ollama.com/library/qwen3-coder:30b-a3b-q4_K_M
- fitmyllm, "NVIDIA GeForce RTX 3090" rig report (measured 2026-07-31, llama.cpp) —
  2507: 207.6 tok/s, 17.9 GB peak; GLM-4.7-Flash: 149.3 tok/s, probes 56%/looping.
  fitmyllm.com/reports/rtx-3090-24gb
- canrunllm, Qwen3-30B-A3B-2507 on RTX 3090 — context×KV-type fit table (64K q8_0 =
  22.9 GB). canrunllm.com/can-i-run/qwen3-30b-a3b-2507/on/rtx-3090
- llmhardware.io, Best LLMs for 32GB VRAM (file listing read 2026-11-22) — Qwen3-32B
  quant ladder + KV/token math (262,144 B/token; 32K f16 = 8.59 GB).
- Qwen3 Technical Report (via chapterpal) — Qwen3-32B BFCL v3 70.3 thinking / 63.0
  non-thinking; arch table (64 layers, 8 KV heads).
- Respan BFCL-v3 table — Qwen3-30B-A3B-Instruct-2507 65.1; Thinking-2507 72.4;
  Qwen3-Coder-30B-A3B 62.2. respan.ai/models/benchmarks/bfcl-v3
- Cerebras Qwen3-Coder-REAP-25B-A3B model card — Qwen3-Coder-30B-A3B BFCL v3 detail
  (Non-Live 83.9 / Live 76.2 / Multi-Turn 29.6 / Overall 63.2), tau² splits.
  huggingface.co/cerebras/Qwen3-Coder-REAP-25B-A3B
- studiovai Qwen3.6-35B-A3B VRAM page — Ollama Q4_K_M 20.2 GiB; KV table (32K = +0.63
  GiB). allthings.how Qwen3.6 GGUF guide — hybrid DeltaNet arch, quant ladder, CUDA
  13.2 note. github.com/cgbarlow/braintrust agent-models survey (2026-08-03) —
  Qwen3.6 vendor agentic numbers, GLM-4.7-Flash BFCL v3 74.6 (third-party) / tau² 79.5
  (vendor), cross-source inconsistency warning.
- 70B offload: mustafa.net LLM tok/s calculator (Llama-3.3-70B split ≈ 0.8–1.3 tok/s;
  Qwen2.5-32B full-GPU 20–35 tok/s); llamabuilds.ai (~1.8 tok/s offload; 42.5 GB file,
  ~47 GB needed at 8K); craftrigs CPU-offload guide (4.2 tok/s tuned; 5–6 community).
- Hermes/Ollama failure evidence: usepolyglot.dev tool-call reliability study (updated
  2026-10-01 — text-channel models score 0% through Hermes); NousResearch/hermes-agent
  issue #152731 (full hermes prompt suppressing tool calls on a small Qwen via Ollama);
  runaihome Qwen3-30B-A3B guide (Ollama 0.15.x Qwen3 speed regression, issue #14740);
  betterclaw.io (Qwen3.8 `/v1` hang, Aug–Oct 2026 — the version-sensitivity lesson).
