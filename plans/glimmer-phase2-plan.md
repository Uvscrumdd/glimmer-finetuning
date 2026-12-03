# Glimmer Fine-Tune — Phase 2 Plan

the operator's authorization (Nov 17 ~14:01): "go ahead and do anything you need. if reasoning needs lowered, lower it. train error handling and general mastery of web browsing. Minus points for getting swatted and plus points for speed and accuracy."

## Goal

Go from the MVP (7 examples, 1 step, eBay add-to-cart only) to a model that is
generally good at web browsing with the tools we gave it: mouse (wdotool),
eyes (CDP/Playwright reads), keyboard navigation, and error handling — on any
site, not just eBay. Reward shaping per the operator: **minus for getting swatted,
plus for speed and accuracy.**

## Status

- **BLOCKED on SSH as of Nov 17 ~14:02.** The Tailscale proxy refuses all
  CONNECT tunnels ("Connection reset by peer") even though the operator turned on
  both the "Other TCP connections" and "Outbound SSH" toggles. HTTP through
  the tunnel works; SSH to server-1050 and server-3090 does not. All execution below needs
  SSH (server-1050 = data, server-3090 = training, browser-vm via server-1050 = driver/bot runs).
  Retry SSH first; start the work the moment it succeeds.
- MVP is complete and proven (see `~/workspace/glimmer-mvp-log.md`):
  `glimmer-ebay` is in Ollama on server-3090. Do NOT overwrite it — train the phase-2
  model as a new tag (`glimmer-ebay-v2`) so the MVP stays as a fallback.

## Reward function (the operator's rule, formalized)

Per run, ground-truth verified (never self-reported):

- Task success (verified outcome, e.g. item actually in cart): **+1.0**
- Task failure: **−0.5**
- Swatted (bot protection / error page / session block triggered by our
  actions): **−1.0** (stacks with failure; a swatted failure is −1.5)
- Speed bonus: **up to +0.3**, scaled by wall time vs a par time for the
  task (faster = more; e.g. full marks at ≤ par, 0 at ≥ 2× par)
- Accuracy bonus: **up to +0.2** for correct first tool choice and no wasted
  or redundant calls (e.g. reaching for the driver first instead of fumbling
  with manual steps; verifying before re-clicking)

Log every run with these components, not just a single number, so the DPO
pairs can be built from real contrasts.

## Step 0 — Fix the driver bug FIRST (before collecting more data)

The MVP found a cart-verification false positive in `~/bin/ebay_add_to_cart.py`
on browser-vm (confirmed by code read, NOT yet fixed): it builds "items" from
all cart-page text including recommendations and matches only the first 25
chars of the title, so a recommendation with an identical title (920045858429)
reported `ok:true` on a dead listing. A bad verifier corrupts training signal
(the model got rewarded for a false success).

Fix: scope parsing to the cart section before "These are for you" and/or match
by `/itm/<id>` in the cart section. Then re-rehearse the no-modal case
end-to-end on a verified-live cheap item. Log the rehearsal.

## Step 1 — Expand the dataset

Current: 19 runs on server-1050 (`~/training/ebay-add-to-cart-runs.jsonl`, rewards
corrected vs ground truth). Target: 40–60 runs covering:

1. **eBay add-to-cart (golden path + variants):** driver-first calls, manual
   step-by-step flows, Allstate modal and no-modal cases, both Chromes.
2. **Error-recovery drills (deliberately injected faults):** stale window ID,
   dead renderer (recover via /json/close + PUT /json/new, no Chrome restart),
   blocked item page (switch Chrome session, don't hammer), ended listing
   (verify live via Browse API BEFORE acting), screen lock killing wdotool
   (loginctl unlock-session), modal overlay intercepting clicks (check for
   modal before re-clicking).
3. **General web browsing (new scope):** navigate to a site by keyboard,
   read/find information on a page via CDP evals, handle a bot wall by going
   human (homepage navigation, stepped mouse, waits — never JS clicks),
   fill/submit a simple form, recover from a hung page. Use ordinary sites
   (not just eBay); keep each task small and ground-truth verifiable.
4. **DPO pairs:** correct vs fumbling for the same situation — e.g. driver
   first vs 10 manual messages; verify-then-click vs hammering a blocked
   page; fresh window discovery vs reusing a stale ID; `--reasoning low` vs
   default reasoning burning the token budget.

Collection loop = rehearsal loop: every run (bot or manual driver run) is
auto-logged by driver v2 to `~/training/ebay-driver-runs.jsonl` on browser-vm;
sync to server-1050 and append to the dataset with ground-truth-corrected rewards.
Verify every practice item is live via the Browse API before use — dead
listings fail silently and cost two test rounds in the MVP.

## Step 2 — Reasoning effort (deployment setting, not training)

Default reasoning fails for tool work: the model burns ~6 min reasoning and
hits the output-token limit before acting. Use `--reasoning low` when invoking
the 3090 bot for tool tasks (`hermes ... -m glimmer-ebay-v2 --reasoning low`).
Also keep reasoning traces SHORT in the training data (concise plan, then act)
so the model learns to think briefly and act, not to ruminate.

## Step 3 — Training run (server-3090, E: drive)

- Base: fresh from `meta-models/Muse-Glimmer-30B` safetensors on E:
  (already downloaded at `E:\glimmer-mvp\base`). Train from base, not from the
  MVP adapter — cleaner signal on the bigger dataset.
- Method: Unsloth QLoRA r16, seq 1024, batch 1, LR 2e-4, 2–3 epochs.
  (Peak VRAM was 21.04 GiB at seq 1024 / 1 step; do NOT raise seq to 2048
  without a VRAM check — likely OOM. Drop to rank 8 if OOM.)
- `TORCHDYNAMO_DISABLE=1` for BOTH training and merge (proven working;
  the inductor/triton path is broken on torch 2.11.0 / triton 3.9.0).
- Environment already exists: `E:\glimmer-mvp\venv` (torch 2.11.0+cu128,
  unsloth 2026.11.6, trl 1.15.0, peft 0.21.3). Reuse it; rebuild only if
  imports break.
- Merge → GGUF convert → Q4_K_M quantize → `ollama create glimmer-ebay-v2`
  (Modelfile copied from `muse-glimmer:30b-q4_K_M` via `ollama show
  --modelfile`; Unsloth skips the Modelfile). E: had 68.8 GB free after the
  MVP — check free space before the run; clean the merged 16-bit safetensors
  after conversion if tight.
- Log everything to `~/workspace/glimmer-mvp-log.md` (same file, new section)
  and to the run log on server-3090.

## Step 4 — Evaluate before any deployment

Run the smoke tests on tasks NOT in the training data, with ground-truth
verification, and score speed / accuracy / swatted per the reward function:

1. eBay add-to-cart on a verified-live cheap item (driver-first? time?
   swatted?).
2. A general browsing task (e.g. find a stated fact on a site's page).
3. Fault injection: stale window ID, dead renderer, blocked page.

Compare `glimmer-ebay-v2` vs the MVP `glimmer-ebay` vs base
`muse-glimmer:30b-q4_K_M` on the same tasks. Deployment to the Discord bot
is the operator's call — report the comparison and do NOT switch the bot over on
MVP/phase-2 success alone.

## Step 5 — Report to the operator

Per-step results (dataset size, training loss/VRAM, merge, ollama create,
smoke-test scores vs baseline), what failed, and the deployment question.
Update the sync log for Rizo and MEMORY.md.

## Standing constraints

- Never check out / buy anything without the operator's explicit go-ahead.
- On the Allstate modal: keep "No, thanks" selected, click Proceed.
- Never log browser-vm out expecting auto-login (fires only at boot).
- Never remove/replace Rizo's SSH key on server-1050; Womble's is an additional line.
- Do not duplicate Rizo's recurring routines (market brief, MAWN/ASUS watches).
- No real RL (would hammer sites live). SFT then DPO only.
