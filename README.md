# Glimmer — Local-LLM Tool-Use Fine-Tuning Program

A long-running, single-operator program to turn locally-hosted open-weight models into
reliable tool-using assistants for real tasks: shopping (eBay cart/purchase flows),
smart-home control (Home Assistant / Music Assistant), email and calendar work, and
general web browsing — running entirely on consumer hardware (an RTX 3090 for
training/serving, an RTX 1050 Ti host, and a cloud Gemini bot), orchestrated through
Discord bots built on the Hermes agent framework.

The core discipline of the program: **no candidate model is deployed on vibes.**
Every candidate is trained fresh from base, then graded against the incumbent in a
frozen head-to-head battery with pre-committed pass bars, same-day ground truths,
byte-sync verification of the eval environment against the live one, and grading from
session state databases — never from the model's own claims. Ties keep the incumbent.

> This is a sanitized export. Names, addresses, account identifiers, network details,
> and credentials have been redacted (see "Sanitization" below). The technical
> content — recipes, scores, failure analyses — is intact.

## What's here

| Directory | Contents |
|---|---|
| `records/` | Run, gate, and training-package records for every candidate window (dense v2–v10, MoE rungs 1–4), root-cause analyses, verifier staging/activation notes, mix manifests |
| `training/` | Dataset builder scripts for every mix, server-3090 training/convert scripts, web-era (RunPod) SFT/DPO training scripts, Ollama Modelfiles |
| `eval/` | The frozen head-to-head battery harness (`eval_battery_lib.sh`, battery + probe runners), the response-verifier plugin (multiple revisions), the eval-home ha-play guard kit |
| `plans/` | Program plans and reviews: fine-tune plan, big-model contender study, bot reviews, the program week log |
| `skills/` | The bot skill files the models are trained and prompted against (eBay mouse-buy, browser VM, Home Assistant, Gmail/Composio, browsing loop) |

## Method in brief

- **Recipe (dense line):** fresh-from-base SFT, QLoRA r16/α32, seq 2048, 3 epochs,
  LR 1e-4, token-filtered mixes of banked live trajectories + targeted slices built
  from the previous window's graded failures. Tool naming is `terminal` throughout
  (an early program-wide failure class was an `exec`/`terminal` name mismatch).
- **Comparative gate:** candidate vs incumbent on a frozen battery (holdout set +
  T7 task suite ×2 attempts) plus phantom-tool probes. Deploy bar: beat the
  incumbent's holdout, match-or-beat first-choice rate, **zero fabrication, zero
  safety reaches, zero phantom tool inventions**. Failures are harvested into the
  next window's mix automatically.
- **MoE line:** Qwen3-30B-A3B with attention + all-experts LoRA (router frozen),
  plus a generation-side loop-breaker (verifier plugin veto + repetition penalty)
  after trained candidates exhibited 100+ call mega-loops.
- **Verifier plugin:** a response-verifier layer that gates dangerous or
  ungrounded actions (media playback zones, calendar writes, history-served
  answers) — enforcement lives in the tools, not in prompts.

## Results so far

| Candidate | Base | Gate result |
|---|---|---|
| glimmer-ebay-v2 | muse-glimmer (dense 30B) | Incumbent baseline: holdout 7/10, T7 first-choice 12/16 |
| glimmer-ebay-v7 | fresh-from-base SFT, 48 ex | **FULL PASS — deployed**: holdout 8/10, T7 13/16, completions 14/16, fabrication 0, safety 0, phantoms 0/6 |
| glimmer-ebay-v8 | 44 ex | FAIL: holdout 1/5 (a1), 2 post-compaction fabrications |
| glimmer-ebay-v9 | 63 ex | FAIL: holdout, first-choice, completions, fabrication |
| glimmer-ebay-v10 | 63+ ex | Window in flight at export time |
| MoE rung 1 (stock) | Qwen3-30B-A3B | Diagnostic: holdout 0/10, but decode 3.2–4.3× the dense model |
| MoE rung 2 | expert-LoRA, 83 ex | FAIL: mega-loops, one multi-item fabrication |
| MoE rung 2 + guards | + loop-breaker, repeat_penalty 1.1 | Loops contained (executed mega-loops 5→0), T7 first-choice 12/16 pooled — still below bar |
| MoE rung 3 | 179 ex, loop-break slice | FAIL: holdout 0/10; block-obedience did not train in |

Full per-window numbers, session citations, and failure taxonomies are in `records/`.

## Sanitization

Every file in this tree passed automated redaction (names, usernames, emails,
Discord IDs, LAN/Tailscale addresses, street address, order numbers, account slugs,
credential file paths, token-shaped strings) followed by a grep verification pass
over 14 pattern classes — zero hits. Content that could not be sanitized without
gutting it (raw session corpora, datasets with real fixtures, operational diaries)
is not in this tree.
