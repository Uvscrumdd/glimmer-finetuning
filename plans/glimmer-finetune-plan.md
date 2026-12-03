# Fine-tuning Glimmer (muse-glimmer:30b-q4_K_M) for tool mastery (eBay add-to-cart as one application)

Research date: 2026-11-17. Model: Meta Muse Glimmer 30B. Hardware: single RTX 3090 24GB (asus-server-3090, Ollama at <lan-ip>:11434). Training data: JSONL run logs at ~/training/ebay-add-to-cart-runs.jsonl on server-1050, plus tool-use incidents.

## Verdict: feasible, but hard and tight — and QLoRA is the only method that fits

Glimmer is a real Apache 2.0 open-weights model with full bf16 weights on Hugging Face, and **QLoRA is the recommended (and only viable) fine-tuning method** on a single 24GB RTX 3090. Unsloth's published number for Glimmer QLoRA is 22.57 GiB peak at rank 16, seq 1024, batch 1 — which is right at the edge of the 3090's ~21.8 GiB usable memory. Full fine-tuning is impossible, 16-bit LoRA does not fit, and you cannot train from the GGUF file. This is a multi-evening project, not a quick win.

The scope is broader than eBay: the goal is for Glimmer to master the *tools themselves* — the mouse (wdotool), the eyes (Playwright/CDP reads), and error handling (dead renderer, blocked pages, stale IDs, garbled URLs, modal present/absent). The eBay add-to-cart runs are one application of those tools. That broader scope does not change the primary method (SFT first), but it changes what data you collect and it makes DPO a more important second stage, because DPO is the mechanism that specifically suppresses fumbling.

The honest framing: the one-command driver script plus the skill is the bigger, already-working lever (it cut the job from ~60 bot messages to ~2 calls). Fine-tuning is the longer-term refinement that makes good tool use the model's *default* instead of something it has to be told each time. Do not expect it to be a magic fix — a bad fine-tune can make tool calling *worse*.

---

## 1. What muse-glimmer:30b-q4_K_M actually is

- **Meta Muse Glimmer 30B**, released 10 Aug 2026 by Meta Superintelligence Labs, **Apache 2.0** (genuine open weights, commercial use allowed), distilled from Muse Spark.
- **Dense ~29.6B parameters**: a 27.85B language model plus a ~1.8B ViT-G/14 perception (vision) encoder. 52 layers, hidden 6656, GQA 32 query / 2 KV heads, SwiGLU, RoPE on local layers only, sliding window 2048, vocab 202,048, context 131,072 tokens. Text + image in, text out.
- **Architecture**: `muse_glimmer` (`MuseGlimmerForConditionalGeneration` in Hugging Face transformers, needs transformers >= 5.15). It is *not* a Qwen or Llama derivative — it is its own architecture with quirks that matter for training (sigmoid-gated attention output, tanh-softcapped logits, local/global attention pattern).
- **Where the weights live**:
  - Full bf16 safetensors: `meta-models/Muse-Glimmer-30B` on Hugging Face (~55–60 GB, 13 shards). **This is what you train from.**
  - Pre-quantized GGUF: `meta-models/Muse-Glimmer-30B-GGUF`.
  - Ollama tag `muse-glimmer:30b-q4_K_M` is the 18 GB GGUF Q4_K_M build — that is the *inference* artifact only.
- **You cannot fine-tune the GGUF.** GGUF is a quantized, lossy, inference-only format (llama.cpp / Ollama). Every source agrees: train from the original safetensors, convert to GGUF at the end. So the price of admission is a ~60 GB download of the bf16 weights, and ~150–200 GB of free disk on the training machine (base + merged copy + GGUF + Ollama blob).
- **Proof other people have already fine-tuned it with LoRA:**
  - `SASVAAI/Muse-Glimmer-30B-rego` — a merged fine-tune of the base, trained with **4-bit NF4 quantized-base LoRA via TRL SFT** (r=16, alpha=32, attention projections only, 416 adapter tensors on `model.language_model`; vision tower bit-identical). Merged weights are 13 safetensors shards, 55.5 GiB.
  - `Frosty40/glimmer-genie-Muse-Glimmer-30B-comb1` — LoRA r=32 on all attention+MLP projections, shipped as a PEFT adapter *and* as a GGUF f16 LoRA adapter, run in llama.cpp against a Q4_K_M base.
  - Axolotl ships an official Glimmer doc with QLoRA configs; Unsloth shipped day-0 support plus free fine-tuning notebooks.

Sources: https://huggingface.co/meta-models/Muse-Glimmer-30B · https://huggingface.co/SASVAAI/Muse-Glimmer-30B-rego · https://huggingface.co/Frosty40/glimmer-genie-Muse-Glimmer-30B-comb1 · https://docs.axolotl.ai/docs/models/muse-glimmer.html

---

## 2. QLoRA on a single RTX 3090 24GB — feasibility, library, VRAM/time

### Why QLoRA and nothing else

| Method | VRAM for a ~30B model | Fits on a 3090 (24 GB, ~21.8 GB usable)? |
|---|---|---|
| Full fine-tuning (Adam) | ~16 bytes/param ≈ 480 GB | **No — not remotely** |
| LoRA, 16-bit base | >40 GB | **No** |
| **QLoRA, 4-bit base + LoRA** | ~21–23 GB (tight) | **Yes, barely — the only path** |

QLoRA works by loading the base model in 4-bit (NF4) so it takes ~16 GB instead of ~60 GB, freezing it, and training only a small low-rank adapter (rank 16 = ~0.2% of parameters) on top. The adapter and its optimizer state are tiny; the base weights dominate. That is the only way a 30B model fits on a 24 GB card.

### Unsloth vs Axolotl vs the rest

**Unsloth — recommended first choice.**

- Official Glimmer support (release + free notebooks, three days after the model launched). HF's own team tested and fine-tuned Glimmer before launch and shipped day-0 transformers support; Unsloth followed immediately.
- The key number: **QLoRA 4-bit, 22.57 GiB peak reserved at batch 1, rank 16, max_seq_length 1024** on a 24 GB card. Unsloth's dynamic 4-bit quantisation shrinks the model from ~56 GB to ~21 GB, which is what makes the 24 GB card work. Unsloth also claims its setup trains Glimmer 1.5× faster with 50% less VRAM than Flash Attention 2 setups.
- Direct export to GGUF + a Modelfile for Ollama (`save_pretrained_gguf`), and `merge_and_unload()` for the merged path.
- Recommended starting point: rank 16, learning rate 2e-4.
- **The catch:** 22.57 GiB "peak reserved" is slightly *above* the 3090's ~21.8 GiB usable memory (24 GB = 22.35 GiB). "Reserved" (PyTorch caching allocator) is more than "allocated", so it may still run — but this is genuinely borderline. Treat it as "fits, but only just, and only at these exact settings."

**Axolotl — the fallback.**

- Official Glimmer doc with YAML configs, built on TRL/PEFT (transparent, easy to inspect and modify). Supports Cut Cross Entropy to cut the large logits memory.
- Quoted VRAM: **~27 GiB (language-model-only QLoRA)** and **~23 GiB (language model + vision tower QLoRA)**. Both are at or above the 3090's usable memory, so Axolotl's defaults will not fit as-is — you would need to trim sequence length and/or rank. (The LM-only number being higher than the LM+vision number is odd and likely reflects different default sequence lengths in the two configs; treat both as "needs trimming for a 3090.")
- Use Axolotl if Unsloth has a problem with the architecture, or if you want the transparency of a YAML config over Unsloth's kernels.

**Others (not recommended as primary):**

- **Plain TRL + PEFT** — what SASVAAI used. Most manual work, most control. A reasonable fallback if both Unsloth and Axolotl have issues.
- **torchtune / TorchTitan** — Meta's own tools support Glimmer, but they are aimed at multi-GPU and are heavier to set up for a single 3090.
- **Poros** — streams the frozen base through the GPU one block at a time, so a 32B QLoRA trains in ~11.6 GB peak. Attractive on paper, but its Glimmer support is unconfirmed. Treat as a research avenue if QLoRA OOMs, not the plan.

### Realistic VRAM and time constraints

- **VRAM:** expect ~22–23 GiB peak. Settings that make it fit: rank 16 (drop to 8 if OOM), 1024-token sequences (drop to 512 if OOM), batch 1 with gradient accumulation 8+, gradient checkpointing on, NF4 with double quantisation, bf16 compute, paged/8-bit AdamW, Cut Cross Entropy, and `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` against fragmentation. If it still OOMs, the levers in order are: shorter sequences → lower rank → fewer trainable modules (attention only, as SASVAAI did) → Poros.
- **Freeze the vision encoder.** Train only the language model (this is what SASVAAI did, and it is sufficient — the tool-use task is text, no images). Axolotl also has a vision-tower config, but it adds complexity for no benefit here.
- **Time.** Training throughput for a 32B-class QLoRA run on a 3090 is roughly ~100 tokens/sec (published estimate for Qwen2.5-32B; Glimmer may be a little slower given its gated attention and softcap). The broader tool-mastery dataset (see §3) is larger than an eBay-only set — budget roughly **2–4 hours of training** for a real run (100–300 examples × ~1,500 tokens × 2–3 epochs). The MVP smoke-test run (§5) is ~15–30 minutes. Add the ~60 GB download, environment setup, and the merge/convert/quantise steps, and the whole first end-to-end pass is **one evening**; a real training run plus evaluation is **a second evening**.

Sources: https://shipwithmuse.live/blog/fine-tune-muse-glimmer · https://github.com/unslothai/unsloth/releases/tag/v0.1.60-beta · https://docs.axolotl.ai/docs/models/muse-glimmer.html · https://www.finetunellm.com/hardware/24gb-gpu-fine-tuning/ · https://axiomi.si/guides/gguf-quantization-explained

---

## 3. Training scope: tool mastery, not just eBay — and how to structure the data

### What the model actually needs to learn

The eBay add-to-cart job is one instance of a general pattern. The model fumbles not because it does not know eBay, but because it does not reliably handle the *tools*. The training data must teach three tool competencies:

**The hands — wdotool (OS-level mouse/keyboard via the GNOME extension).**
- wdotool runs **on browser-vm via SSH, never on server-1050**. Running it locally on server-1050 gives exit 127/2 and wastes a turn. The session env vars are mandatory (`DBUS_SESSION_BUS_ADDRESS`, `XDG_RUNTIME_DIR`, `WAYLAND_DISPLAY`, `XDG_CURRENT_DESKTOP`, `XDG_SESSION_TYPE`), plus `timeout 20` guards.
- **Re-discover window IDs every run** (`wdotool search`) — they change on every Chrome restart. Never reuse a saved ID.
- **Frame position from `wdotool getwindowgeometry`, never `screenX/screenY`** (those report 0,0 on Wayland).
- **Coordinate math, fresh every time:** x = winX + cssX×dpr; y = winY + chrome + cssY×dpr, where chrome = outerH − innerH×dpr. Never reuse saved coordinates — they go stale when the window moves, resizes, zooms, or the page scrolls.
- **Re-verify the pointer position immediately before each click, and move+click back-to-back** (the pointer drifts — e.g. the operator's physical mouse).
- **Keyboard navigation** (Ctrl+L, type URL, Return) with a short sleep after Ctrl+L and after typing — typing too fast drops the first characters and produces a garbled URL that Chrome turns into a Google search.

**The eyes — Playwright/CDP reads.**
- Reading is done through CDP evals (find button rects, check `:hover`, verify page state). Reading never navigates.
- **Never `page.goto` on an eBay item page** — it gets flagged. Navigate by keyboard/mouse only.
- **Always check `:hover` before clicking** — it is the only confirmation the pointer is actually on the intended target.
- **Verify the URL is really the page you think it is** (a garbled typed URL lands on a Google search, not the cart) **and verify the specific item is present** (not just "the cart is not empty").
- The Allstate Proceed button lives in a **shadow DOM** — it is found only by walking shadow roots.

**Error handling — recognising failure and recovering instead of hammering.**
- **Dead renderer:** page URL is empty and every eval times out → close the tab via CDP `/json/close`, restart Chrome via its start script, reopen the page via `/json/new`, verify. Do not keep evaluating a dead tab.
- **Blocked / error page:** eBay's "Something went wrong" or an Error Page → do not retry immediately and do not hammer it (repeated loads extend the block) → wait, or switch to the other Chrome (the block is per-session).
- **Stale window ID:** `getwindowgeometry` returns empty → the ID changed on restart → re-run `wdotool search` and use the new ID.
- **Garbled typed URL:** the address bar shows a Google search for `s://...` → re-navigate with sleeps after Ctrl+L and after typing, then verify the URL.
- **Allstate modal absent:** after clicking Add to cart, if no Proceed button is found in the shadow DOM, do **not** error out — the item may have been added directly without the modal (this happens for some listings). Go straight to cart verification and let the cart contents decide success or failure.
- **Pointer drift:** the position check fails → re-move to the target, re-verify, then click.

### How to structure the training data

The data should be a **curriculum of tool-use competence**, not just eBay trajectories. All examples are full multi-turn transcripts in OpenAI Messages format (the format Axolotl/TRL expect), with tool calls as `tool_calls` entries and tool outputs as `tool` turns, rendered through Glimmer's chat template. Tool `arguments` must be a dict, not a JSON string. The assistant's tool-call turn is trained like any other turn; the tool output is masked (it is input, not text the model writes). Keep the reasoning-strength setting consistent between training and inference (it is set in the system prompt; default `high`).

**Three kinds of SFT examples (all "chosen" / correct behaviour):**

1. **Golden-path driver invocations.** The task, then a single call to the one-command driver (`ebay_add_to_cart.py --port … --window … --item …`) with a fresh window ID, then the verified result. This teaches the model that the driver is the default — one call, not fifteen manual steps. Vary the item, the port, and the window ID so it does not memorise a single case.
2. **Manual step-by-step flows.** The same job done the long way (navigate by keyboard → find button → get geometry → compute coords → move → hover-check → click → find Proceed → move → hover-check → click → verify cart). This is the fallback for when the driver fails, and it teaches the coordinate math and the hover-check discipline explicitly.
3. **Error-recovery trajectories — the most valuable kind.** A run where something goes wrong and the model recovers correctly. Each one is a short transcript: the fault is observed (dead renderer / error page / empty geometry / Google-search URL / missing modal / pointer drift), the model diagnoses it, takes the correct recovery step, and verifies the recovery worked. These teach the model what to do when the happy path breaks, which is exactly where it currently fumbles. Sources for these: (a) log real incidents as they happen (the run logs already capture failures — make sure the *recovery* is logged too, not just the failure); (b) deliberately inject faults in rehearsal and record the correct recovery (e.g. close a tab to create a dead renderer, pass a stale window ID, type without sleeps, pick a listing whose modal does not appear).

**DPO pairs (stage 2) — correct tool use vs fumbling, same situation:**

For each situation, a chosen trajectory (correct) and a rejected trajectory (fumbling). These are cheap to build by taking a good trajectory and mutating one step into the known mistake:

| Situation | Chosen (correct) | Rejected (fumbling) |
|---|---|---|
| Running wdotool | SSH to browser-vm, with env vars and `timeout 20` | Run wdotool locally on server-1050 (exit 127) |
| Window ID | `wdotool search`, use the fresh ID | Reuse a saved ID from a previous session (empty geometry) |
| Coordinates | Re-measure rect + geometry before the click | Reuse saved screen coords (stale, wrong target) |
| Before clicking | Move, verify `:hover`, then click | Click blind, hit the modal overlay / wrong button |
| Navigation | Ctrl+L, type with sleeps, Return; verify URL | `page.goto` on the item page (gets swatted) |
| Blocked page | Wait, switch to the other Chrome | Hammer the blocked page repeatedly (extends the block) |
| Modal absent | Skip to cart verification | Error out / keep searching for Proceed forever |
| The job itself | Call the one-command driver | Fumble through ~15 manual steps with stale data |

These pairs directly encode "plus for correct tool use, minus for fumbling" — which is the reward signal the operator described, expressed as preferences.

### Does the broader scope change the recommendation?

**The primary method does not change: SFT first, DPO second, real RL not recommended.** But the broader scope changes two things:

- **What goes into SFT.** It is no longer just "good eBay runs". It is a curriculum: golden-path driver calls, manual flows, and (most importantly) error-recovery trajectories. The recovery trajectories are what teach the model to stop fumbling when things go wrong.
- **DPO becomes more important.** In the eBay-only framing, DPO was a nice-to-have refinement. In the tool-mastery framing, DPO is the mechanism that specifically suppresses fumbling — and the contrast pairs are cleaner here than in the eBay-only case, because the wrong behaviour is *objectively* wrong (wrong host, stale ID, no hover check), not just slower. So DPO is still stage 2 (after SFT), but it is a more central part of the plan, not an afterthought. The VRAM constraint that keeps it second is unchanged: DPO needs a policy model plus a frozen reference model, which at 30B does not fit on 24 GB unless you use the precompute-reference-log-probs trick (compute the reference scores in a separate first pass, then train with only the policy in memory).

**Why SFT first (recap, in plain terms):** SFT = show the model the right answer and have it imitate it. DPO = show it a good and a bad answer and teach it to prefer the good one. RL = let it act live and score it. SFT fits in VRAM (one model, ~22.6 GiB), is proven on Glimmer (SASVAAI used TRL SFT), and directly teaches the procedure. The reward signal is used as a data filter for SFT (only fast, unblocked, correctly-executed runs become examples) and as the pair-construction signal for DPO. Real RL would need the model driving the browser live during training — it would hammer eBay and get blocked *while training* — so it is out of scope.

**Data-collection implication:** the JSONL run logs alone are not enough for the broader scope. You need (a) the eBay run logs (already being collected), (b) logged error/recovery incidents (record the recovery, not just the failure), and (c) deliberately generated recovery drills and DPO contrast pairs (synthesised by mutating good trajectories). The rehearsal loop the operator wants *is* the data-collection loop — keep rehearsing, and log the recoveries, not just the successes.

Sources: https://docs.axolotl.ai/docs/models/muse-glimmer.html · https://www.mnsai.io/learn/08-choosing-the-lever/apply/fine-tuning/preference_tuning_dpo_rlhf · https://acta.ai/blogs/train-llms-with-reinforcement-learning-trl-and-openenv

---

## 4. Getting the fine-tuned model back into Ollama

Two paths. Path A is the recommended one; Path B is lighter but less proven for Glimmer specifically.

### Path A — merged weights (recommended, most robust)

1. After training, merge the LoRA adapter into the base: `model.merge_and_unload()` → a full bf16 model (~55–60 GB, safetensors).
2. Convert to GGUF with llama.cpp: `python llama.cpp/convert_hf_to_gguf.py <merged-dir> --outfile glimmer-ebay-f16.gguf --outtype f16`. Use a current llama.cpp — it must support the `muse_glimmer` architecture (the official GGUF repo proves it does).
3. Quantise to 4-bit: `llama-quantize glimmer-ebay-f16.gguf glimmer-ebay-q4_k_m.gguf q4_k_m` (~18 GB). Quantise from the 16-bit file, never re-quantise an existing 4-bit file.
4. Write a Modelfile next to it:
   ```
   FROM ./glimmer-ebay-q4_k_m.gguf
   ```
   (The GGUF carries the chat template, so tool calling should survive; verify this in the smoke test.)
5. `ollama create glimmer-ebay -f Modelfile` on asus-server-3090, then `ollama run glimmer-ebay` to smoke-test it.
6. Point the Discord bot at the new model: change the model name in the hermes config on server-1050 (the bot calls Ollama over the network, so only the model name changes — no code change on server-1050).

This exact path is proven by SASVAAI, who ship merged bf16 weights plus GGUF quants for their Glimmer fine-tune.

### Path B — adapter only (lighter, needs a smoke test)

1. Export the trained LoRA adapter as a GGUF file (Unsloth's `model.save_pretrained_gguf(...)` writes the adapter as GGUF and a Modelfile automatically).
2. Modelfile:
   ```
   FROM muse-glimmer:30b-q4_K_M
   ADAPTER ./adapter.gguf
   ```
3. `ollama create glimmer-ebay -f Modelfile` and test.

The adapter is only ~100–500 MB, so this is far lighter on disk. Frosty40 proves a GGUF LoRA adapter works with a Glimmer Q4_K_M base under llama.cpp. But I found no confirmed example of Ollama's `ADAPTER` directive working with Glimmer specifically, so treat this as "test it; fall back to Path A if Ollama refuses it or the behaviour is wrong."

### What can go wrong

- **Chat template / tool-call format loss.** The biggest behavioural risk. Glimmer uses a specific Harmony-style template with `<|start|>` turns and an ATEM XML call block. If the merged GGUF or the Modelfile drops or mangles the template, the model will emit malformed tool calls and be *worse* than the base model. Always diff the template and run a tool-call smoke test before deploying.
- **Disk space.** Budget ~200 GB free on asus-server-3090 (60 GB base + 60 GB merged + 18 GB GGUF + Ollama's copy).
- **Converter support.** `convert_hf_to_gguf.py` must recognise `muse_glimmer`. It does in current llama.cpp (the official GGUF repo exists), but pin a recent build.
- **Quantisation loss.** Re-quantising merged bf16 to Q4_K_M costs roughly ~1% on benchmarks (Meta's own figure for their 17 GB K-quant). Acceptable.
- **Vision encoder.** The merged model includes the vision tower (frozen, bit-identical). The GGUF conversion must handle the multimodal model — again, the official GGUF repo proves it works, but it is one more moving part.
- **Regression.** A fine-tune on a narrow task can degrade general ability (catastrophic forgetting / overfitting on a small dataset). Mitigate with low epochs (2–3), low LR, and mixing in a little general instruction data. Always evaluate the fine-tuned model against the base model on the same rehearsal task before switching the bot over.

Sources: https://kusuma.dev/en/blog/fine-tune-llm-unsloth-ollama/ · https://cohorte.co/blog/run-llms-locally-with-ollama-privacy-first-ai-for-developers-in-2025 · https://huggingface.co/SASVAAI/Muse-Glimmer-30B-rego · https://huggingface.co/Frosty40/glimmer-genie-Muse-Glimmer-30B-comb1

---

## 5. Minimum viable first step (prove the pipeline before investing)

The smallest thing that proves the whole loop works, in order:

1. **Move the data.** Copy `~/training/ebay-add-to-cart-runs.jsonl` from server-1050 to asus-server-3090. Training must run on the 3090 machine (server-1050 only has a GTX 1050 Ti 4 GB — far too small).
2. **Download the base weights.** `hf download meta-models/Muse-Glimmer-30B` to asus-server-3090 (~60 GB). This is unavoidable and is the single biggest cost of the MVP.
3. **Build a tiny dataset.** Convert the 5–10 *best* logged runs (fast, unblocked, driver-script) into OpenAI Messages format transcripts — and include **at least one error-recovery example** (e.g. a stale window ID that was re-discovered, or a modal that did not appear and was handled by going to cart verification). The MVP must prove the model can learn recovery, not just the happy path.
4. **Tiny training run.** Unsloth QLoRA, rank 16, seq 1024, batch 1, 1 epoch. Goal is not a good model — it is to prove the training loop runs, fits in VRAM, and saves an adapter. Expect ~15–30 minutes of training.
5. **Round-trip.** Merge the adapter, convert to GGUF Q4_K_M, `ollama create glimmer-ebay`, and run **two smoke tests**: (a) give it the eBay add-to-cart task and check that it reaches for the driver script instead of fumbling through manual steps; (b) a **fault-injection test** — give it a stale window ID (or a dead-renderer symptom) and check that it re-discovers the ID (or recovers the renderer) instead of erroring out or hammering.
6. **Decide.** If both smoke tests pass, scale up: grow the dataset from ongoing rehearsal runs (the rehearsal loop *is* the data-collection loop — log the recoveries, not just the successes), train 2–3 epochs on 100–300 examples, evaluate against the base model on the same rehearsal tasks, and only then switch the bot over. If any step fails, you have spent an evening, not a week.

---

## 6. Risks and honest caveats

- **VRAM is right at the edge.** Unsloth's 22.57 GiB peak vs ~21.8 GiB usable on a 3090 means an out-of-memory crash is a live possibility; be ready to drop to rank 8 or 512-token sequences. Axolotl's configs quote even higher (~23–27 GiB), so their defaults will not fit as-is.
- **The dataset is small and will stay small for a while — and the broader scope makes it bigger.** A handful of logged eBay runs is enough for the MVP smoke test but not for real tool mastery. You need dozens of good runs *plus* recovery trajectories *plus* DPO contrast pairs. The recovery drills and contrast pairs have to be deliberately generated (fault injection, mutation of good trajectories), not just collected. That is real data work, on top of the training itself.
- **The reward signal is noisy.** eBay blocking is partly random and timing-dependent, so "swatted" is a noisy label for "bad behaviour". This matters more for DPO than for SFT.
- **The workflow is still changing.** The driver script is being debugged right now (garbled cart URL, verification gaps, dead-renderer recovery). Training on trajectories from an older version of the workflow teaches stale behaviour. Stabilise the workflow first, then collect the training data.
- **Uncertain payoff.** The skill document already tells the model exactly what to do, and the one-command driver already removed the fumbling. Fine-tuning mainly makes good tool use the *default* (fewer tokens spent deciding). It may only be a marginal gain over a good skill + driver — and a bad fine-tune can make things worse. Measure before/after on the same rehearsal task (including a fault-injection test); do not deploy on faith.
- **The training data has to be rendered, not just logged.** The JSONL records actions and rewards; SFT needs full model-output transcripts in the chat template, and DPO needs matched chosen/rejected pairs. That converter script (and the pair-construction step) is a real piece of work.
- **Time.** Realistically this is 2–4 evenings spread over a week or two (setup + download, MVP, real run, evaluation, deployment), assuming nothing goes wrong. It is not a one-command job.
